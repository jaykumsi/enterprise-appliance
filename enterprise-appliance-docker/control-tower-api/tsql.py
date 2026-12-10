"""Parse the company T-SQL scripts (schema_solution.sql, data_setup.sql) into plain Python structures."""
import re
from dataclasses import dataclass, field
from decimal import Decimal


def snake(name: str) -> str:
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)
    return s.lower()


@dataclass
class Column:
    name: str
    type: str                 # base type, lower case: int, bit, date, datetime, datetimeoffset, decimal, varchar, nvarchar
    args: tuple = ()          # (length,) or (precision, scale)
    nullable: bool = True
    default: str | None = None  # T-SQL default expression without outer parentheses

    @property
    def snake(self) -> str:
        return snake(self.name)


@dataclass
class ForeignKey:
    name: str
    columns: list
    ref_table: str
    ref_columns: list


@dataclass
class Table:
    schema: str
    name: str
    columns: list = field(default_factory=list)
    primary_key: list = field(default_factory=list)
    pk_name: str = ""
    uniques: list = field(default_factory=list)        # [(name, [cols])]
    checks: list = field(default_factory=list)         # [(name, tsql_expr)]
    foreign_keys: list = field(default_factory=list)

    @property
    def snake(self) -> str:
        return snake(self.name)

    def column(self, name):
        return next(c for c in self.columns if c.name == name)

    def parents(self):
        """Tables this one references, excluding itself."""
        return [fk.ref_table for fk in self.foreign_keys if fk.ref_table != self.name]

    def valid(self, row):
        """True when row passes every CHECK constraint (a NULL result passes, as in SQL)."""
        if not hasattr(self, "_check_fns"):
            self._check_fns = [compile_check(expr) for _, expr in self.checks]
        return all(f(row) is not False for f in self._check_fns)

    def allowed_values(self, col):
        """Values from a CHECK (Col IN ('a','b')) constraint, or None."""
        for _, expr in self.checks:
            m = re.fullmatch(rf"\s*{re.escape(col)}\s+IN\s*\((.*)\)\s*", expr)
            if m:
                return re.findall(r"'((?:[^']|'')*)'", m.group(1))
        return None


_IDENT = r"\[?([A-Za-z0-9_]+)\]?"
_CREATE = re.compile(rf"CREATE TABLE {_IDENT}\.{_IDENT} \((.*?)\n\);", re.S)
_COLUMN = re.compile(
    r"\[(\w+)\]\s+([a-z][a-z0-9]*)(?:\(([^)]*)\))?\s*(NOT NULL|NULL)?(?:\s+DEFAULT\s+\((.*)\))?\s*$", re.I)


def _cols(text):
    return [c.strip().strip("[]") for c in text.split(",")]


def parse_schema(sql: str) -> list:
    tables = []
    for schema, name, body in _CREATE.findall(sql):
        t = Table(schema, name)
        for raw in body.split("\n"):
            line = raw.strip().rstrip(",")
            if not line:
                continue
            if line.startswith("CONSTRAINT"):
                m = re.match(r"CONSTRAINT \[(\w+)\] (.*)$", line)
                cname, rest = m.group(1), m.group(2)
                if rest.startswith("PRIMARY KEY"):
                    t.pk_name = cname
                    t.primary_key = _cols(re.search(r"\((.*)\)", rest).group(1))
                elif rest.startswith("UNIQUE"):
                    t.uniques.append((cname, _cols(re.search(r"\((.*)\)", rest).group(1))))
                elif rest.startswith("CHECK"):
                    t.checks.append((cname, re.match(r"CHECK \((.*)\)$", rest).group(1)))
                elif rest.startswith("FOREIGN KEY"):
                    fm = re.match(rf"FOREIGN KEY \((.*?)\) REFERENCES {_IDENT}\.{_IDENT} \((.*?)\)", rest)
                    t.foreign_keys.append(ForeignKey(cname, _cols(fm.group(1)), fm.group(3), _cols(fm.group(4))))
                else:
                    raise ValueError(f"Unsupported constraint in {name}: {line}")
                continue
            m = _COLUMN.match(line)
            if not m:
                raise ValueError(f"Unsupported column definition in {name}: {line}")
            col, typ, args, null, default = m.groups()
            parsed_args = tuple(int(a) if a.strip().isdigit() else a.strip() for a in args.split(",")) if args else ()
            t.columns.append(Column(col, typ.lower(), parsed_args, (null or "NULL").upper() == "NULL", default))
        tables.append(t)
    if not tables:
        raise ValueError("No CREATE TABLE statements found")
    return tables


# ---------- CHECK expressions ----------

_TOKEN = re.compile(r"\s*(?:(?P<num>-?\d+(?:\.\d+)?)|(?P<str>N?'(?:[^']|'')*')|(?P<op><>|<=|>=|=|<|>|\(|\)|,)"
                    r"|(?P<word>\[?[A-Za-z_][A-Za-z0-9_]*\]?))")


def _tokens(expr):
    out, i = [], 0
    while i < len(expr):
        if expr[i:].strip() == "":
            break
        m = _TOKEN.match(expr, i)
        if not m:
            raise ValueError(f"Unsupported CHECK syntax: {expr}")
        i = m.end()
        if m.group("num"):
            out.append(("val", Decimal(m.group("num"))))
        elif m.group("str"):
            out.append(("val", m.group("str").lstrip("N")[1:-1].replace("''", "'")))
        elif m.group("op"):
            out.append(("op", m.group("op")))
        else:
            w = m.group("word").strip("[]")
            out.append(("kw", w.upper()) if w.upper() in ("AND", "OR", "NOT", "IS", "NULL", "IN", "BETWEEN",
                                                         "LEN", "LTRIM", "RTRIM") else ("col", w))
    return out


def _num(v):
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, (int, float)):
        return Decimal(str(v))
    return v


def compile_check(expr):
    """A function row -> True, False or None (unknown) for the T-SQL CHECK subset the company scripts use:
    AND, OR, NOT, comparisons, BETWEEN, IN, IS [NOT] NULL and LEN(LTRIM(RTRIM(col)))."""
    toks = _tokens(expr)
    pos = [0]

    def peek(k=0):
        return toks[pos[0] + k] if pos[0] + k < len(toks) else (None, None)

    def take(kind=None, value=None):
        tok = peek()
        if (kind and tok[0] != kind) or (value and tok[1] != value):
            raise ValueError(f"Unsupported CHECK syntax: {expr}")
        pos[0] += 1
        return tok

    def operand():
        kind, v = peek()
        if kind == "val":
            take()
            return lambda r, v=v: v
        if kind == "col":
            take()
            return lambda r, c=v: _num(r.get(c))
        if kind == "kw" and v in ("LEN", "LTRIM", "RTRIM"):
            take()
            take("op", "(")
            inner = operand()
            take("op", ")")
            if v == "LEN":
                return lambda r: None if inner(r) is None else Decimal(len(str(inner(r)).rstrip()))
            strip = str.lstrip if v == "LTRIM" else str.rstrip
            return lambda r: None if inner(r) is None else strip(str(inner(r)))
        if kind == "op" and v == "(":
            take()
            f = disjunction()
            take("op", ")")
            return f
        raise ValueError(f"Unsupported CHECK syntax: {expr}")

    def compare(a, op, b):
        if a is None or b is None:
            return None
        return {"=": a == b, "<>": a != b, "<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[op]

    def predicate():
        kind, v = peek()
        if kind == "kw" and v == "NOT":
            take()
            f = predicate()
            return lambda r: None if f(r) is None else not f(r)
        if kind == "op" and v == "(":   # a parenthesised condition (operands never start with one here)
            take()
            f = disjunction()
            take("op", ")")
            return f
        left = operand()
        kind, v = peek()
        if kind == "kw" and v == "IS":
            take()
            neg = peek() == ("kw", "NOT")
            if neg:
                take()
            take("kw", "NULL")
            return lambda r: (left(r) is not None) if neg else (left(r) is None)
        if kind == "kw" and v == "BETWEEN":
            take()
            lo = operand()
            take("kw", "AND")
            hi = operand()

            def between(r):
                a, b = compare(left(r), ">=", lo(r)), compare(left(r), "<=", hi(r))
                return None if a is None or b is None else a and b
            return between
        if kind == "kw" and v == "IN":
            take()
            take("op", "(")
            vals = [operand()]
            while peek() == ("op", ","):
                take()
                vals.append(operand())
            take("op", ")")
            return lambda r: None if left(r) is None else any(left(r) == f(r) for f in vals)
        if kind == "op" and v in ("=", "<>", "<", ">", "<=", ">="):
            take()
            right = operand()
            return lambda r, op=v: compare(left(r), op, right(r))
        raise ValueError(f"Unsupported CHECK syntax: {expr}")

    def conjunction():
        parts = [predicate()]
        while peek() == ("kw", "AND"):
            take()
            parts.append(predicate())

        def f(r):
            vals = [p(r) for p in parts]
            return False if False in vals else (None if None in vals else True)
        return f

    def disjunction():
        parts = [conjunction()]
        while peek() == ("kw", "OR"):
            take()
            parts.append(conjunction())

        def f(r):
            vals = [p(r) for p in parts]
            return True if True in vals else (None if None in vals else False)
        return f

    fn = disjunction()
    if pos[0] != len(toks):
        raise ValueError(f"Unsupported CHECK syntax: {expr}")
    return fn


# ---------- data ----------

_INSERT = re.compile(r"INSERT INTO \[\w+\]\.\[(\w+)\] \(([^)]*)\) VALUES\s*\n", re.I)


def _tuples(sql, pos):
    """Yield raw value lists from '(..),(..);' starting at pos. Returns (rows, end_pos)."""
    rows, n = [], len(sql)
    i = pos
    while i < n:
        while i < n and sql[i] in " \r\n\t,":
            i += 1
        if i >= n or sql[i] != "(":
            break
        i += 1
        row, cur = [], []
        while True:
            ch = sql[i]
            if ch == "N" and sql[i + 1] == "'" and not cur:
                i += 1
                continue
            if ch == "'":
                j = i + 1
                buf = []
                while True:
                    if sql[j] == "'":
                        if j + 1 < n and sql[j + 1] == "'":
                            buf.append("'")
                            j += 2
                            continue
                        break
                    buf.append(sql[j])
                    j += 1
                row.append(("s", "".join(buf)))
                i = j + 1
                cur = ["<str>"]
                continue
            if ch in ",)":
                if cur and cur != ["<str>"]:
                    row.append(("v", "".join(cur).strip()))
                cur = []
                i += 1
                if ch == ")":
                    break
                continue
            cur.append(ch)
            i += 1
        rows.append(row)
    return rows, i


def _convert(col: Column, raw):
    kind, text = raw
    if kind == "v" and text.upper() == "NULL":
        return None
    t = col.type
    if t in ("int", "bigint", "smallint", "tinyint"):
        return int(text)
    if t == "bit":
        return text in ("1", "true", "True")
    if t in ("decimal", "numeric", "money"):
        return Decimal(text)
    if t == "date":
        s = text.replace("-", "")
        return f"{s[0:4]}-{s[4:6]}-{s[6:8]}"
    return text  # strings and ISO timestamps stay as text


def parse_data(sql: str, tables: list) -> dict:
    """Return {table_name: [row dict, ...]} with typed values (keys are original column names)."""
    by_name = {t.name: t for t in tables}
    data = {t.name: [] for t in tables}
    for m in _INSERT.finditer(sql):
        table = by_name[m.group(1)]
        cols = [table.column(c.strip()) for c in m.group(2).split(",")]
        rows, _ = _tuples(sql, m.end())
        for raw in rows:
            data[table.name].append({c.name: _convert(c, v) for c, v in zip(cols, raw)})
    return data
