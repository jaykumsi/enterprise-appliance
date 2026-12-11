"""Write the "Full source system" SQL question book of a company from its question spec, checking every answer.

    python domains/full_model/full_sql_bank.py healthcare

The questions are in full_sql/<slug>.py: a list QUESTIONS of dicts with
    level  'Beginner' | 'Intermediate' | 'Advanced' | 'Expert'
    sub    subtopic (Reference data, Coverage periods, ...)
    title  short title
    q      the question students read (Markdown). Expert questions may use {rows}, {first} etc.: see fill() below.
    sql    the reference answer in T-SQL (a string, or a list of statements; the last one returns the result)
    note   optional teaching note for the instructor file
    expect optional function(dataframe) -> bool, an extra check of what the question promises (for example no rows)

Every answer runs against the company's full data (sql/full/schema_solution.sql + data_setup.sql) in DuckDB, with
the T-SQL names kept. translate() maps the few T-SQL functions the answers use to DuckDB, so write answers with:
DATEDIFF(unit, a, b), DATEADD(unit, n, d), DATEFROMPARTS, EOMONTH, YEAR/MONTH/DAY, DATEPART(quarter|month|..., d),
ISNULL, LEN, CAST, COALESCE, CASE, window functions and STRING_AGG(x, sep) WITHIN GROUP (ORDER BY ...).
Avoid TOP, FORMAT, CONVERT styles, string + (use CONCAT) and integer division (write 100.0 * a / b): those differ between the two engines.

Output: domains/<company>/sql/questions/FULL_SYSTEM.md (students) and sql/solutions/FULL_SYSTEM.md (instructors,
with the real result of every answer).
"""
import importlib
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOMAINS = HERE.parent
REPO = DOMAINS.parent
sys.path[:0] = [str(DOMAINS / 'SQL' / 'Excerises'), str(REPO / 'enterprise-appliance-docker' / 'control-tower-api'),
                str(HERE)]
from company_paths import FOLDERS   # noqa: E402
import tsql                          # noqa: E402  (the Control Tower's T-SQL parser)

LEVELS = ('Beginner', 'Intermediate', 'Advanced', 'Expert')
LETTER = {'Beginner': 'B', 'Intermediate': 'I', 'Advanced': 'A', 'Expert': 'E'}
FILE = 'FULL_SYSTEM.md'
SHOW = 5   # result rows shown in the instructor file


# ---------- T-SQL -> DuckDB ----------

def _calls(sql, name):
    """Yield (start, open_paren, end) of every call of function `name` (case-insensitive), innermost last."""
    out = []
    for m in re.finditer(rf'\b{name}\s*\(', sql, re.I):
        depth, i = 0, m.end() - 1
        while i < len(sql):
            depth += {'(': 1, ')': -1}.get(sql[i], 0)
            if depth == 0:
                break
            i += 1
        out.append((m.start(), m.end() - 1, i))
    return out


def _args(text):
    """Split a call's argument text on top-level commas."""
    parts, depth, cur = [], 0, ''
    for ch in text:
        depth += {'(': 1, ')': -1}.get(ch, 0)
        if ch == ',' and depth == 0:
            parts.append(cur.strip())
            cur = ''
        else:
            cur += ch
    return parts + [cur.strip()]


def _rewrite(sql, name, fn):
    """Replace every call of `name` (innermost first) with fn(args)."""
    while True:
        calls = _calls(sql, name)
        if not calls:
            return sql
        start, op, end = calls[-1]
        sql = sql[:start] + fn(_args(sql[op + 1:end])) + sql[end + 1:]


def translate(sql):
    s = re.sub(r'\[(\w+)\]', r'\1', sql)
    s = re.sub(r'\bISNULL\s*\(', 'coalesce(', s, flags=re.I)
    s = re.sub(r'\bLEN\s*\(', 'length(', s, flags=re.I)
    s = re.sub(r"\bN'", "'", s)
    s = _rewrite(s, 'DATEDIFF', lambda a: f"date_diff('{a[0].lower()}', {a[1]}, {a[2]})")
    s = _rewrite(s, 'DATEADD', lambda a: f"({a[2]} + INTERVAL ({a[1]}) {a[0].upper()})")
    s = _rewrite(s, 'DATEPART', lambda a: f"date_part('{a[0].lower()}', {a[1]})")
    s = _rewrite(s, 'DATEFROMPARTS', lambda a: f"make_date({', '.join(a)})")
    s = _rewrite(s, 'EOMONTH', lambda a: f"last_day({a[0]})")
    # STRING_AGG(x, sep) WITHIN GROUP (ORDER BY y)  ->  string_agg(x, sep ORDER BY y)
    while True:
        m = re.search(r'\bWITHIN\s+GROUP\s*\(\s*ORDER\s+BY\s+', s, re.I)
        if not m:
            break
        depth, i = 1, m.end()
        while depth:
            depth += {'(': 1, ')': -1}.get(s[i], 0)
            i += 1
        order = s[m.end():i - 1]
        close = s.rstrip()[:m.start()].rstrip()
        j = len(close) - 1          # the ')' that ends STRING_AGG(...)
        s = close[:j] + f' ORDER BY {order})' + s[i:]
    # a CTE that references itself is recursive: T-SQL infers it, DuckDB needs WITH RECURSIVE
    for name in re.findall(r'\b(\w+)\s+AS\s*\(', s):
        body = s[s.find(name):]
        if re.search(rf'\b(FROM|JOIN)\s+{name}\b', body) and not re.match(r'\s*WITH\s+RECURSIVE', s, re.I):
            s = re.sub(r'^(\s*)WITH\s', r'\1WITH RECURSIVE ', s, count=1, flags=re.I)
            break
    return s


# ---------- data ----------

_TYPES = {'int': 'INTEGER', 'bigint': 'BIGINT', 'smallint': 'SMALLINT', 'tinyint': 'SMALLINT', 'bit': 'BOOLEAN',
          'date': 'DATE', 'datetime': 'TIMESTAMP', 'datetime2': 'TIMESTAMP', 'smalldatetime': 'TIMESTAMP',
          'datetimeoffset': 'TIMESTAMPTZ'}


def _duck_type(c):
    if c.type in ('decimal', 'numeric'):
        return f'DECIMAL({c.args[0]},{c.args[1]})' if len(c.args) == 2 else 'DECIMAL(18,2)'
    return _TYPES.get(c.type, 'VARCHAR')


def database(folder):
    """A DuckDB connection with the company's full data, tables and columns named as in SQL Server."""
    import duckdb
    import pandas as pd
    d = DOMAINS / folder / 'sql' / 'full'
    tables = tsql.parse_schema((d / 'schema_solution.sql').read_text(encoding='utf-8'))
    data = tsql.parse_data((d / 'data_setup.sql').read_text(encoding='utf-8'), tables)
    con = duckdb.connect()
    con.execute(f'CREATE SCHEMA {tables[0].schema}')
    for t in tables:
        cols = ', '.join(f'"{c.name}" {_duck_type(c)}' for c in t.columns)
        con.execute(f'CREATE TABLE {t.schema}."{t.name}" ({cols})')
        frame = pd.DataFrame(data[t.name], columns=[c.name for c in t.columns]).astype(object)
        for c in t.columns:  # decimals go in as text: DuckDB would guess DECIMAL(p,s) from the first values only
            if c.type in ('decimal', 'numeric'):
                frame[c.name] = frame[c.name].map(lambda v: None if v is None else str(v))
        con.register('_rows', frame)
        con.execute(f'INSERT INTO {t.schema}."{t.name}" SELECT '
                    + ', '.join(f'CAST("{c.name}" AS {_duck_type(c)})' for c in t.columns) + ' FROM _rows')
        con.unregister('_rows')
    return con, tables


# ---------- output ----------

def _cell(v):
    if v is None or (isinstance(v, float) and v != v):
        return 'NULL'
    if isinstance(v, float):
        return f'{v:.2f}'.rstrip('0').rstrip('.') if v != int(v) else str(int(v))
    if isinstance(v, Decimal):
        return format(v.normalize(), 'f') if v == v.to_integral() else str(v)
    s = str(v)
    return s[:-9] if s.endswith(' 00:00:00') else s


def result_table(cols, rows):
    out = ['| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)]
    out += ['| ' + ' | '.join(_cell(v).replace('|', '\\|') for v in r) + ' |' for r in rows[:SHOW]]
    return '\n'.join(out)


def fill(text, cols, rows):
    """Expert questions can quote the expected result: {rows} (row count), {first} (first row as text)."""
    first = ', '.join(f'{c} = {_cell(v)}' for c, v in zip(cols, rows[0])) if rows else ''
    return text.replace('{rows}', f'{len(rows):,}').replace('{first}', first)


def build(slug):
    folder = FOLDERS[slug]
    spec = importlib.import_module(f'full_sql.{slug}')
    con, tables = database(folder)
    schema = tables[0].schema
    model = json.loads((DOMAINS / folder / 'sql' / 'full' / 'model.json').read_text(encoding='utf-8'))
    added = [t['name'] for t in model['tables'] if t['extension']]
    prefix = f'{schema.upper()}-FULL'
    counts, failures, items = {lv: 0 for lv in LEVELS}, [], []
    for q in spec.QUESTIONS:
        counts[q['level']] += 1
        qid = f"{prefix}-{LETTER[q['level']]}{counts[q['level']]:02d}"
        stmts = q['sql'] if isinstance(q['sql'], list) else [q['sql']]
        try:
            for s in stmts[:-1]:
                con.execute(translate(s))
            cur = con.execute(translate(stmts[-1]))
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            if 'expect' in q:
                import pandas as pd
                if not q['expect'](pd.DataFrame(rows, columns=cols)):
                    raise AssertionError('expect() is False for the result: ' + repr(rows[:SHOW]))
        except Exception as e:  # noqa: BLE001 - report every failing answer
            failures.append((qid, f'{type(e).__name__}: {e}\n--- DuckDB SQL ---\n{translate(stmts[-1])}'))
            cols, rows = [], []
        items.append(dict(q, id=qid, cols=cols, rows=rows, stmts=stmts))

    co = spec.COMPANY
    head = [f'# {co}: full source system', '',
            f'[Domain guide](../../domain.html) · [Full data dictionary](../../lakehouse/README.md) · '
            f'[Course table definitions](DOMAIN_GUIDE.md) · [All assignments](README.md)', '',
            spec.INTRO, '',
            f'**Setup.** Run [`sql/full/schema_solution.sql`](../full/schema_solution.sql) and then '
            f'[`sql/full/data_setup.sql`](../full/data_setup.sql) in an empty practice database. That creates all '
            f'{len(tables)} tables of the `{schema}` schema with {sum(t["row_count"] for t in model["tables"]):,} rows. '
            f'The course tables have the same rows as `sql/data_setup.sql`, so your other assignments still work on it.', '',
            f'Tables added around the course tables: {", ".join(f"`{n}`" for n in added)}.', '',
            f'**{sum(counts.values())} questions:** '
            + ', '.join(f'{counts[lv]} {lv}' for lv in LEVELS)
            + '. Beginner uses one idea, Intermediate combines tables, Advanced needs several steps and care with '
              'grain and NULLs, and Expert questions are small projects with the expected result stated, so you can '
              'check your own answer.', '']
    student = head[:]
    teacher = [f'# {co}: full source system — instructor solutions', '',
               f'[Student questions](../questions/{FILE}) · [Instructor index](README.md)', '',
               'Every reference answer below was run against the full data (sql/full/), and the result shown is the '
               'real one: the row count and the first rows. Any answer with the same rows is correct; column names '
               'and row order only matter where the question asks for them.', '']
    for lv in LEVELS:
        mine = [x for x in items if x['level'] == lv]
        if not mine:
            continue
        student += [f'## {lv}', '']
        teacher += [f'## {lv}', '']
        for x in mine:
            text = fill(x['q'].strip(), x['cols'], x['rows'])
            student += [f'### {x["id"]}: {x["title"]}', '', f'*{x["sub"]}*', '', text, '']
            teacher += [f'### {x["id"]}: {x["title"]}', '', f'*{x["sub"]}*', '', text, '', '**Reference answer**', '',
                        '```sql', ';\nGO\n'.join(s.strip().rstrip(';') for s in x['stmts']) + ';', '```', '',
                        f'**Result on the full data:** {len(x["rows"]):,} row{"s" if len(x["rows"]) != 1 else ""}'
                        + ((':' if len(x['rows']) <= SHOW else f'; the first {SHOW}:') if x['rows'] else '.'), '']
            if x['rows']:
                teacher += [result_table(x['cols'], x['rows']), '']
            if x.get('note'):
                teacher += [f'**Teaching note:** {x["note"].strip()}', '']
    sql = DOMAINS / folder / 'sql'
    (sql / 'questions' / FILE).write_text('\n'.join(student), encoding='utf-8', newline='\n')
    (sql / 'solutions' / FILE).write_text('\n'.join(teacher), encoding='utf-8', newline='\n')
    every_sql = ' '.join(s for x in items for s in x['stmts'])
    unused = [t.name for t in tables if not re.search(rf'\b{schema}\.{t.name}\b', every_sql)]
    if unused:   # every table of the source system must appear in at least one answer
        failures.append(('TABLES', 'no question uses: ' + ', '.join(unused)))
    for qid, err in failures:
        print(f'\n--- FAIL {qid}\n{err}')
    print(f'{slug}: {sum(counts.values())} questions '
          + ' '.join(f'{LETTER[lv]}{counts[lv]}' for lv in LEVELS) + f', {len(failures)} failures')
    return not failures


if __name__ == '__main__':
    ok = all(build(s) for s in (sys.argv[1:] or []))
    sys.exit(0 if ok else 1)
