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
