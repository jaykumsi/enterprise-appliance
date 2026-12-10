"""Company datasets at enterprise scale: initial loads of a target record count, and recurring delta batches.

Tables are split into two kinds:
- Master tables (customers, products, branches, accounts): no date columns. They stay small.
- Transaction tables (orders, payments, transactions, encounters): tables with dates, plus the tables that belong to
  them (order items belong to orders). These grow to reach the target.
- Reference tables whose dates describe the thing itself, not an event (an employee's hire date, a store's opening
  date, a coupon's validity window): REFERENCE_TABLES. They are master tables.
- A one-to-one table whose primary key is also the key of a master row (a customer's profile, a product's specs)
  describes that master row, so it is a master table too, dates or not. In a delta batch its new rows belong to
  master rows the same batch inserts (a new customer and their profile).
"Event" tables are the transaction tables with no transaction parent (orders, shipments, but also dated reference
tables such as price history). The others hang off them, through their first link to a transaction table. A child
row whose link is empty (a stock movement with no production order) is an event of its own. Event tables grow in
proportion to their size, so orders grow fast and price history slowly.

Initial load of T records, counted across all tables:
- T at or below the fixture size: the first k event rows plus their child rows, and only the master rows those rows
  use. k is chosen so the total is as close to T as possible.
- T above the fixture size: the whole fixture, plus clones of event rows (each with its own child rows) until the
  total reaches T, each event table in proportion to its fixture size. Clones get new IDs, unique codes rebuilt from
  the ID, and dates moved back one, two or three years, so the history covers several years. Master tables are not
  cloned.

Delta batch of N records, so students can see all of CRUD. Every table gets at least one INSERT, one UPDATE and
one DELETE in every batch (tiny batches grow a little to make room for that):
- about 20% UPDATEs to rows of the initial load: a status, else an amount, a count, a flag or a text value such as a
  region taken from another row,
- about 10% DELETEs, and no foreign key is ever left dangling:
  - transaction tables: a row of the initial load together with its child rows (an order with its order items and
    payments), never a row that another row points to sideways (ParentOrderID). At most half of a table's initial
    rows are ever deleted.
  - master tables: rows that earlier batches inserted and that nothing uses yet (a customer who never ordered).
    Batch 1 has none yet, so it inserts one such row and deletes it at the end of the batch.
  A deleted row is never updated or deleted again.
- the rest INSERTs: clones of event rows with their child rows, dated on the batch date, plus about 1% new master rows
  (at least two per master table).
Every row carries change_type (INSERT, UPDATE or DELETE), change_ts and batch_id. A DELETE row carries the row as it
was before it was deleted.

Everything is generated in chunks through a callback, so a million rows never sit in memory at once, and generated
the same way every time for the same inputs.
"""
import base64
import datetime as dt
import math
import random
import re
import zlib
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

TARGETS = {"small": 200, "medium": 100_000, "large": 1_000_000}
FILES = {"small": 1, "medium": 10, "large": 100}   # files per big table in an initial load
MIN_ROWS_PER_FILE = 1_000                           # small tables aren't split below this
DELTA_ROWS_PER_FILE = 10_000
UPDATE_SHARE = 0.20
DELETE_SHARE = 0.10
MAX_DELETED_SHARE = 0.5                             # never delete more than half of a table's initial rows
NEW_MASTER_SHARE = 0.01
CHUNK = 5_000                                       # rows per callback
_DATE_TYPES = ("date", "datetime", "datetime2", "smalldatetime", "datetimeoffset")


# ---------- company model ----------

def extension_of(t):
    """The table whose row t describes one-to-one (its primary key is also a foreign key to that table), or None."""
    if len(t.primary_key) != 1:
        return None
    return next((f.ref_table for f in t.foreign_keys if f.columns == t.primary_key and f.ref_table != t.name), None)


# Reference data with dates that describe the thing itself, not an event. These stay master tables.
REFERENCE_TABLES = {"Employees", "Stores", "Clinics", "Drivers", "Advisors", "Coupons", "Promotions",
                    "PatientCoverages", "LoyaltyMembers"}


def transactional(tables):
    """Names of the transaction tables (tables in parent-first order): a date column or a transaction parent, except
    reference tables and one-to-one tables of master rows."""
    tx = set()
    for t in tables:
        if any(p in tx for p in t.parents()):
            tx.add(t.name)
        elif (any(c.type in _DATE_TYPES for c in t.columns) and extension_of(t) is None
              and t.name not in REFERENCE_TABLES):
            tx.add(t.name)
    return tx


class Model:
    """Everything about one company's fixture that generation needs, computed once."""

    def __init__(self, tables, data, custom=()):
        self.tables, self.data = tables, data
        self.custom = set(custom)   # tables added on the S3 card (custom_tables.py)
        self.by_name = {t.name: t for t in tables}
        tx = transactional(tables)
        self.transactional = tx
        # master one-to-one tables: {table: master table it describes}
        self.extensions = {t.name: extension_of(t) for t in tables if t.name not in tx and extension_of(t)}
        self.masters = [t.name for t in tables if t.name not in tx]
        roots = [t.name for t in tables if t.name in tx and not any(p in tx for p in t.parents())]
        # child table -> (parent table, fk column) for transactional children
        self.children = defaultdict(list)
        self.child_index = {}
        self.event_rows = {e: data[e] for e in roots}   # rows cloned as events of their own
        for t in tables:
            if t.name in tx and t.name not in roots:
                fk = next(f for f in t.foreign_keys if f.ref_table in tx and f.ref_table != t.name)
                self.children[fk.ref_table].append((t.name, fk.columns[0]))
                idx = defaultdict(list)
                for r in data[t.name]:
                    idx[r[fk.columns[0]]].append(r)
                self.child_index[t.name] = idx
                if idx.get(None):     # rows with no parent: events of their own
                    self.event_rows[t.name] = idx[None]
        self.events = [t.name for t in tables if t.name in self.event_rows]
        self.counts = {t.name: len(data[t.name]) for t in tables}
        self.total = sum(self.counts.values())
        self.first_ids = {t.name: max((r[t.primary_key[0]] for r in data[t.name]), default=0) + 1 for t in tables}
        self.last_date = self._last_date()
        referenced = {fk.ref_table for t in tables for fk in t.foreign_keys if fk.ref_table != t.name}
        self.leaf_masters = [m for m in self.masters if m not in referenced]
        # Transaction rows are deleted together with their child rows. A row another row points to sideways (a self
        # reference such as ParentOrderID, or a second link to a transaction table) is protected. Clones keep only
        # such links to fixture rows, so the fixture tells us every protected row.
        self.parent_of = {c: (p, col) for p, kids in self.children.items() for c, col in kids}
        self.protected = self.protected_in(data)
        self.deletable = [n for n in self.tables_in_order() if n in tx and len(self.by_name[n].primary_key) == 1]
        # For each transaction table: fixture event rows whose clone brings at least one row of that table.
        self._selections = {}
        self.sources = defaultdict(list)
        for e in self.events:
            pk = self.by_name[e].primary_key[0]
            for r in self.event_rows[e]:
                for name in self._subtree_tables(e, r[pk]):
                    if len(self.sources[name]) < 50:
                        self.sources[name].append((e, r))

    def protected_in(self, rows_by_table):
        """{table: pks} of transaction rows another row points to sideways, among the given rows."""
        out = defaultdict(set)
        for t in self.tables:
            link = self.parent_of.get(t.name)
            for f in t.foreign_keys:
                if f.ref_table in self.transactional and (f.ref_table == t.name or not link
                                                          or f.columns[0] != link[1]):
                    out[f.ref_table].update(r[f.columns[0]] for r in rows_by_table[t.name]
                                            if r[f.columns[0]] is not None)
        return out

    def tables_in_order(self):
        return [t.name for t in self.tables]

    def _subtree_tables(self, name, pk):
        found = {name}
        for child, col in self.children.get(name, ()):
            cpk = self.by_name[child].primary_key[0]
            for cr in self.child_index[child].get(pk, ()):
                found |= self._subtree_tables(child, cr[cpk])
        return found

    def subtree(self, name, row):
        """[(table, row)] for row and all its child rows (fixture rows only), children first."""
        out = []
        pk = self.by_name[name].primary_key[0]
        for child, col in self.children.get(name, ()):
            for cr in self.child_index[child].get(row[pk], ()):
                out += self.subtree(child, cr)
        return out + [(name, row)]

    def _last_date(self):
        last = None
        for t in self.tables:
            for c in t.columns:
                if c.type in _DATE_TYPES:
                    for r in self.data[t.name]:
                        v = r[c.name]
                        if v:
                            d = dt.date.fromisoformat(v[:10])
                            last = d if last is None or d > last else last
        return last or dt.date(2024, 12, 31)

    def batch_date(self, batch):
        return self.last_date + dt.timedelta(days=batch)

    # ----- subset selection -----

    def _select(self, k):
        """The first k rows of each event table, their children, and only the master rows they need."""
        kept = {}
        tx = self.transactional
        for t in self.tables:
            if t.name not in tx:
                continue
            link = self.parent_of.get(t.name)
            first = self.event_rows.get(t.name, [])[:k]
            if link:
                parent = self.by_name[link[0]]
                keys = {r[parent.primary_key[0]] for r in kept[link[0]]}
                ids = {id(r) for r in first}
                rows = [r for r in self.data[t.name] if r[link[1]] in keys or id(r) in ids]
            else:
                rows = first
            # A second link to a transaction table (an order line's batch) must point at a kept row: empty it, or
            # drop the row when it can't be empty.
            for f in t.foreign_keys:
                col = f.columns[0]
                if f.ref_table in tx and f.ref_table != t.name and (not link or col != link[1]):
                    ref = self.by_name[f.ref_table]
                    have = {r[ref.primary_key[0]] for r in kept.get(f.ref_table, ())}
                    if t.column(col).nullable:
                        rows = [r if r[col] is None or r[col] in have else {**r, col: None} for r in rows]
                    else:
                        rows = [r for r in rows if r[col] in have]
            kept[t.name] = _filter_self(t, rows)
        needed = defaultdict(set)

        def need(t, rows):
            for fk in t.foreign_keys:
                if fk.ref_table in tx or fk.ref_table == t.name:
                    continue
                col = fk.columns[0]
                needed[fk.ref_table].update(r[col] for r in rows if r[col] is not None)

        for name in tx:
            need(self.by_name[name], kept[name])
        for t in reversed(self.tables):
            if t.name in self.masters and t.name not in self.leaf_masters:
                pk = t.primary_key[0]
                ids = set(needed[t.name])
                by_pk = {r[pk]: r for r in self.data[t.name]}
                for f in t.foreign_keys:     # a self reference (a manager, a parent category): keep that row too
                    if f.ref_table == t.name:
                        todo = list(ids)
                        while todo:
                            r = by_pk.get(todo.pop())
                            v = r and r[f.columns[0]]
                            if v is not None and v not in ids:
                                ids.add(v)
                                todo.append(v)
                kept[t.name] = [r for r in self.data[t.name] if r[pk] in ids]
                need(t, kept[t.name])
        for name in self.leaf_masters:
            t = self.by_name[name]
            ok = []
            for r in self.data[name]:
                if all(r[f.columns[0]] is None or r[f.columns[0]] in needed[f.ref_table]
                       for f in t.foreign_keys if f.ref_table != name):
                    ok.append(r)
            kept[name] = _filter_self(t, ok)
        return kept

    def selection(self, target):
        """(kept fixture rows by table, generated: bool) for an initial load of `target` records."""
        if target in self._selections:
            return self._selections[target]
        if target >= self.total:
            result = ({t.name: self.data[t.name] for t in self.tables}, target > self.total)
        else:
            n = max(len(self.event_rows[e]) for e in self.events)
            lo, hi = 1, n
            best = None
            while lo <= hi:
                mid = (lo + hi) // 2
                kept = self._select(mid)
                total = sum(len(v) for v in kept.values())
                if best is None or abs(total - target) < abs(best[1] - target):
                    best = (kept, total)
                if total < target:
                    lo = mid + 1
                elif total > target:
                    hi = mid - 1
                else:
                    break
            result = (best[0], False)
        self._selections[target] = result
        return result


def _filter_self(t, rows):
    """Drop self references (ParentOrderID) that point outside the rows kept."""
    self_fks = [f.columns[0] for f in t.foreign_keys if f.ref_table == t.name]
    if not self_fks:
        return list(rows)
    pk = t.primary_key[0]
    keys = {r[pk] for r in rows}
    return [r if all(r[c] is None or r[c] in keys for c in self_fks)
            else {**r, **{c: None for c in self_fks if r[c] not in keys}} for r in rows]


# ---------- cloning ----------

def _shift(col, value, days):
    if value is None or not days:
        return value
    if col.type == "date":
        return (dt.date.fromisoformat(value) + dt.timedelta(days=days)).isoformat()
    d = dt.datetime.fromisoformat(value.replace("Z", "+00:00")) + dt.timedelta(days=days)
    return d.isoformat(timespec="milliseconds")


def _anchor_date(t, row):
    for c in t.columns:
        if c.type in _DATE_TYPES and row.get(c.name):
            return dt.date.fromisoformat(row[c.name][:10])
    return None


def _unique_text(value, new_id, old_day, new_day, max_len):
    """Rebuild a unique code from the new ID: swap the embedded date, then the last run of digits."""
    if old_day and new_day and old_day != new_day:
        value = value.replace(old_day.strftime("%Y%m%d"), new_day.strftime("%Y%m%d"))
    idstr = str(new_id)
    runs = list(re.finditer(r"\d+", value))
    if runs:
        m = runs[-1]
        run = m.group(0)
        digits = run[:len(run) - len(idstr)] + idstr if len(run) >= len(idstr) else idstr
        value = value[:m.start()] + digits + value[m.end():]
    elif "@" in value:
        local, domain = value.split("@", 1)
        value = f"{local}+{idstr}@{domain}"
    else:
        value = f"{value}-{idstr}"
    return value[-max_len:] if max_len and len(value) > max_len else value


class Cloner:
    """Clones fixture rows with new IDs, keeping unique values unique across everything generated."""

    def __init__(self, model, next_ids, base_masters=None, rng=None, fresh=False, sideways=None):
        """fresh: a delta batch. Rows of earlier batches and of a generated initial load aren't known here, so a
        unique combination of master links (a warehouse and product) is made unique with a master row new in this
        batch. sideways: {transaction table: ids} rows a second link may point at when the base is a subset (rows
        other rows already point at sideways, which are never deleted)."""
        self.m = model
        self.fresh = fresh
        self.sideways = sideways
        self.next_ids = dict(next_ids)
        self.rng = rng or random.Random(0)
        self.base_masters = base_masters      # {master table: [pk values]} when the base is a subset
        self.base_master_sets = {k: set(v) for k, v in (base_masters or {}).items()}
        self.new_masters = defaultdict(list)
        self.used_new = defaultdict(set)
        self._value_cache = {}
        self.extended = defaultdict(set)      # {one-to-one master table: master ids that got a row in this run}
        self.last_id = None
        self.taken = {}
        for t in model.tables:
            for _, cols in t.uniques:
                key = (t.name, tuple(cols))
                self.taken[key] = {hash(tuple(r[c] for c in cols)) for r in model.data[t.name]}

    def _master_value(self, table, value, allow_new):
        if allow_new and self.new_masters[table] and self.rng.random() < 0.2:
            value = self.rng.choice(self.new_masters[table])
            self.used_new[table].add(value)
            return value
        if self.base_masters is not None and value not in self.base_master_sets.get(table, ()):
            choices = self.base_masters.get(table)
            if choices:
                return self.rng.choice(choices)
            if self.new_masters[table]:   # the subset has no row of this table: use one this batch inserted
                value = self.rng.choice(self.new_masters[table])
                self.used_new[table].add(value)
        return value

    def clone(self, t, r, days, emit, parent=None, allow_new_masters=False):
        """Clone row r of table t (and, for transaction tables, its child rows). Returns rows emitted."""
        pk = t.primary_key[0]
        new_id = self.next_ids[t.name]
        row = dict(r)
        row[pk] = new_id
        for fk in t.foreign_keys:
            col = fk.columns[0]
            old = r[col]
            if old is None:
                continue
            if fk.ref_table == t.name:
                row[col] = None if t.column(col).nullable else old
            elif parent and fk.ref_table == parent[0]:
                row[col] = parent[1]
            elif fk.ref_table in self.m.masters:
                row[col] = self._master_value(fk.ref_table, old, allow_new_masters)
            elif self.sideways is not None and old not in self.sideways.get(fk.ref_table, ()):
                ok = sorted(self.sideways.get(fk.ref_table, ()))
                if t.column(col).nullable:
                    row[col] = None
                elif ok:
                    row[col] = self.rng.choice(ok)
                else:
                    return 0
        ext = self.m.extensions.get(t.name)
        if ext:   # one-to-one row of a master row: give it a master row new in this batch that has none yet
            free = next((v for v in self.new_masters[ext] if v not in self.extended[t.name]), None)
            if free is None:
                return 0
            row[pk] = free
        anchor = _anchor_date(t, r)
        if days:
            for c in t.columns:
                if c.type in _DATE_TYPES:
                    row[c.name] = _shift(c, row[c.name], days)
        new_day = anchor + dt.timedelta(days=days) if anchor else None
        for _, cols in t.uniques:
            key = (t.name, tuple(cols))
            taken = self.taken[key]
            if len(cols) == 1 and isinstance(row[cols[0]], str):
                c = t.column(cols[0])
                max_len = c.args[0] if c.args and isinstance(c.args[0], int) else None
                value = _unique_text(row[cols[0]], new_id, anchor, new_day, max_len)
                while hash((value,)) in taken:
                    value = _unique_text(value + "x", new_id, None, None, max_len)
                row[cols[0]] = value
            elif self.fresh and self._needs_fresh(t, cols, parent):
                if not self._fresh_combo(t, row, cols, taken):
                    return 0
            elif hash(tuple(row[c] for c in cols)) in taken and not self._fix_combo(t, row, cols, taken):
                return 0
            taken.add(hash(tuple(row[c] for c in cols)))
        if ext:
            self.extended[t.name].add(row[pk])
            self.used_new[ext].add(row[pk])    # the master row is now in use, so it is never deleted
        else:
            self.next_ids[t.name] = new_id + 1
        self.last_id = row[pk]
        emit(t.name, row)
        count = 1
        for child, col in self.m.children.get(t.name, ()):
            for cr in self.m.child_index[child].get(r[pk], ()):
                count += self.clone(self.m.by_name[child], cr, days, emit, (t.name, new_id), allow_new_masters)
        return count

    def new_master(self, t, r, emit):
        if self.clone(t, r, 0, emit):
            self.new_masters[t.name].append(self.last_id)
            return 1
        return 0

    def _needs_fresh(self, t, cols, parent):
        """A unique key of master links and plain values only: no date, no new key of this clone."""
        if any(c in t.primary_key or t.column(c).type in _DATE_TYPES for c in cols):
            return False
        for f in t.foreign_keys:
            if f.columns[0] in cols and (f.ref_table in self.m.transactional or f.ref_table == t.name):
                return False
        return any(f.columns[0] in cols and f.ref_table in self.m.masters for f in t.foreign_keys)

    def _fresh_combo(self, t, row, cols, taken):
        """Point one master link of the key at a master row new in this batch, so the combination is unused."""
        for col in reversed(cols):
            fk = next((f for f in t.foreign_keys if f.columns == [col] and f.ref_table in self.m.masters
                       and f.ref_table != t.name), None)
            if not fk or not self.new_masters[fk.ref_table]:
                continue
            # other values a key column may take (an address type), when every new master row has this one
            others = [[(c, v) for v in self._values(t, c) if v != row[c]] for c in cols if c != col]
            for cand in self.new_masters[fk.ref_table]:
                for change in [()] + [(cv,) for group in others for cv in group]:
                    trial = {**row, col: cand, **dict(change)}
                    if hash(tuple(trial[c] for c in cols)) not in taken and t.valid(trial):
                        row.update(trial)
                        self.used_new[fk.ref_table].add(cand)
                        return True
        return False

    def _values(self, t, col):
        """The values a column takes: its CHECK list, else its distinct fixture values when there are a few."""
        allowed = t.allowed_values(col)
        if allowed:
            return allowed
        if (t.name, col) not in self._value_cache:
            seen = sorted({r[col] for r in self.m.data[t.name] if r[col] is not None}, key=str)
            self._value_cache[(t.name, col)] = seen if len(seen) <= 12 else []
        return self._value_cache[(t.name, col)]

    def _fix_combo(self, t, row, cols, taken):
        """Repoint one foreign-key column of a composite unique key until the combination is unused."""
        for col in reversed(cols):
            fk = next((f for f in t.foreign_keys if f.columns == [col] and f.ref_table != t.name), None)
            if not fk:
                continue
            parent = self.m.by_name[fk.ref_table]
            if self.base_masters is not None and fk.ref_table in self.base_masters:
                candidates = list(self.base_masters[fk.ref_table])
            elif self.sideways is not None and fk.ref_table in self.m.transactional:
                candidates = sorted(self.sideways.get(fk.ref_table, ()))
            else:
                candidates = [x[parent.primary_key[0]] for x in self.m.data[fk.ref_table]]
            self.rng.shuffle(candidates)
            for cand in candidates[:2000]:
                if hash(tuple(cand if c == col else row[c] for c in cols)) not in taken:
                    row[col] = cand
                    return True
        return False


# ---------- initial load ----------

def initial_plan(model, target, files):
    """Expected rows per table and rows per part file, so writers can split as they go."""
    kept, generated = model.selection(target)
    if generated:
        extra = target - model.total
        tx_total = sum(model.counts[n] for n in model.transactional) or 1
        expected = {t.name: model.counts[t.name] + (round(extra * model.counts[t.name] / tx_total)
                                                    if t.name in model.transactional else 0) for t in model.tables}
    else:
        expected = {name: len(rows) for name, rows in kept.items()}
    per_file = {name: max(MIN_ROWS_PER_FILE, math.ceil(n / files)) if files > 1 else max(n, 1)
                for name, n in expected.items()}
    return {"expected": expected, "rows_per_file": per_file, "total": sum(expected.values())}


def initial(model, target, emit, progress=None):
    """Emit the initial load row by row through emit(table_name, row). Returns next_ids after it."""
    kept, generated = model.selection(target)
    produced = 0
    for t in model.tables:
        for r in kept[t.name]:
            emit(t.name, r)
            produced += 1
        if progress:
            progress(produced)
    if not generated:
        return dict(model.first_ids)
    cloner = Cloner(model, model.first_ids)
    events = [(model.by_name[e], model.event_rows[e]) for e in model.events]
    # Event tables grow in proportion to their size next to the company's biggest event table: one order clone per
    # round, a store clone only now and then.
    ref = max((len(model.event_rows[e]) for e in model.events if e not in model.custom), default=0)
    share = {e: min(1.0, len(model.event_rows[e]) / ref) if ref else 1.0 for e in model.events}
    i = 0
    while produced < target:
        for t, rows in events:
            if t.name in share and int((i + 1) * share[t.name]) == int(i * share[t.name]):
                continue
            r = rows[i % len(rows)]
            years_back = 1 + (i // len(rows)) % 3
            produced += cloner.clone(t, r, -365 * years_back, emit)
        i += 1
        if progress and i % 200 == 0:
            progress(produced)
    if progress:
        progress(produced)
    return cloner.next_ids


# ---------- delta batches ----------

_INT_TYPES = ("int", "bigint", "smallint", "tinyint")
_TEXT_TYPES = ("varchar", "nvarchar", "char", "nchar")


def _changed(t, row, batch, rows=None):
    """A copy of row with one business column changed (varies by batch), or None if nothing sensible to change.
    Tries, in order: a status-like column with allowed values, an amount, a count, a yes/no flag, a text value
    (region, city, ...) taken from another row of `rows`, then a date moved a few days later. The first change that
    passes every CHECK constraint of the table wins (a refund amount only with status Refunded, and so on)."""
    for u in _candidates(t, row, batch, rows):
        if t.valid(u):
            return u
    return None


def _candidates(t, row, batch, rows):
    fk_cols = {c for fk in t.foreign_keys for c in fk.columns}
    unique_cols = {c for _, cols in t.uniques for c in cols}
    fixed = set(t.primary_key) | fk_cols | unique_cols
    free = [c for c in t.columns if c.name not in fixed and row.get(c.name) is not None]
    for col in sorted(free, key=lambda c: "status" not in c.name.lower()):
        allowed = t.allowed_values(col.name)
        if allowed and len(allowed) > 1 and row[col.name] in allowed:
            i = allowed.index(row[col.name])
            step = batch % len(allowed) or 1
            for k in range(len(allowed) - 1):
                yield {**row, col.name: allowed[(i + step + k) % len(allowed)]}
    for col in free:
        if col.type in ("decimal", "numeric", "money") and not t.allowed_values(col.name):
            scale = col.args[1] if len(col.args) == 2 else 2
            for pct in (batch % 9 + 1, -(batch % 9 + 1)):
                factor = Decimal(1) + Decimal(pct) / 100
                yield {**row, col.name: (row[col.name] * factor).quantize(Decimal(1).scaleb(-scale), ROUND_HALF_UP)}
    for col in free:
        if col.type in _INT_TYPES and not t.allowed_values(col.name):
            yield {**row, col.name: row[col.name] + batch % 5 + 1}
            yield {**row, col.name: row[col.name] - 1}
    for col in free:
        if col.type == "bit":
            v = row[col.name]
            yield {**row, col.name: (not v) if isinstance(v, bool) else 1 - int(v)}
    for col in sorted(free, key=lambda c: c.name.lower().endswith("name")):
        if col.type in _TEXT_TYPES and rows and not t.allowed_values(col.name):
            values = sorted({r[col.name] for r in rows[:500] if r.get(col.name) and r[col.name] != row[col.name]})
            if values:
                yield {**row, col.name: values[batch % len(values)]}
    for col in reversed(free):   # last resort: the latest date (an end, due or delivery date) a few days later
        if col.type in _DATE_TYPES:
            yield {**row, col.name: _shift(col, row[col.name], batch % 5 + 1)}


class _Found(Exception):
    pass


def _replay(model, base_target, wanted, roots):
    """Rows of a generated initial load, rebuilt by replaying its (deterministic) generation.
    wanted: {table: set(pk)} rows to find. roots: {table: set(pk)} rows (also in wanted) whose child rows are wanted
    too. Returns ({table: {pk: row}}, {table: {pk: [(table, row)] subtree, children first}})."""
    found = {name: {} for name in wanted}
    remaining = [sum(len(v) for v in wanted.values())]
    if not remaining[0]:
        return found, {}
    parent_of = {c: (p, col) for p, kids in model.children.items() for c, col in kids}
    owner = {}          # (table, pk) -> (root table, root pk), for rows inside a wanted subtree
    subtrees = defaultdict(dict)

    def capture(name, row):
        t = model.by_name[name]
        pk = row[t.primary_key[0]]
        if remaining[0] <= 0 and name in model.events and pk >= model.first_ids[name]:
            raise _Found   # a new generated event row: every wanted subtree is complete
        link = parent_of.get(name)
        if link and (link[0], row[link[1]]) in owner:
            root = owner[(link[0], row[link[1]])]
            owner[(name, pk)] = root
            subtrees[root[0]][root[1]].insert(0, (name, row))
        ids = wanted.get(name)
        if ids and pk in ids and pk not in found[name]:
            found[name][pk] = row
            remaining[0] -= 1
            if pk in roots.get(name, ()):
                owner[(name, pk)] = (name, pk)
                subtrees[name][pk] = [(name, row)]
    try:
        initial(model, base_target, capture)
    except _Found:
        pass
    return found, subtrees


def _pick(rng, pool, n, exclude):
    """n distinct values from pool (a range or list), none of them in exclude."""
    if n <= 0 or not len(pool):
        return set()
    sample = rng.sample(pool, min(len(pool), n + len(exclude)))
    return set([x for x in sample if x not in exclude][:n])


def pack_ids(ids):
    """{table: set of ints} as compact strings, for load state that has to stay small."""
    out = {}
    for name, values in ids.items():
        values, prev, parts = sorted(values), 0, []
        for v in values:
            parts.append(str(v - prev))
            prev = v
        out[name] = base64.b64encode(zlib.compress(",".join(parts).encode(), 9)).decode()
    return out


def unpack_ids(packed):
    out = {}
    for name, text in (packed or {}).items():
        raw = zlib.decompress(base64.b64decode(text)).decode()
        total, values = 0, set()
        for part in raw.split(",") if raw else []:
            total += int(part)
            values.add(total)
        out[name] = values
    return out


def encode_rows(model, rows_by_table):
    """Rows as JSON-safe dicts (decimals as text), for load state."""
    return {name: [{k: (str(v) if isinstance(v, Decimal) else v) for k, v in r.items()} for r in rows]
            for name, rows in rows_by_table.items() if rows}


def decode_rows(model, encoded):
    out = {}
    for name, rows in (encoded or {}).items():
        t = model.by_name.get(name)
        if not t:
            continue
        dec = {c.name for c in t.columns if c.type in ("decimal", "numeric", "money")}
        out[name] = [{k: (Decimal(v) if k in dec and v is not None else v) for k, v in r.items()} for r in rows]
    return out


SPARE_KEEP = 50      # unused master rows remembered per table, for deleting in later batches
SPARE_KEEP_TX = 20   # inserted transaction rows (with their children) remembered per table, as a fallback


def encode_trees(model, trees):
    return {n: [[[c, encode_rows(model, {c: [r]})[c][0]] for c, r in tree] for tree in lst]
            for n, lst in trees.items() if lst}


def decode_trees(model, encoded):
    return {n: [[(c, decode_rows(model, {c: [r]})[c][0]) for c, r in tree] for tree in lst]
            for n, lst in (encoded or {}).items() if n in model.by_name}


def delta(model, base_target, batch, records, next_ids, seed, emit, progress=None, initial_ids=None, deleted=None,
          spare=None, spare_tx=None, day=None, stream=False):
    """Emit delta batch `batch` of about `records` rows, with INSERT, UPDATE and DELETE rows for every table.

    initial_ids: next_ids right after the initial load. With it, updates and deletes also hit generated rows.
    deleted: {table: set(pk)} deleted by earlier batches; they're never updated or deleted again.
    spare: {table: [row]} master rows inserted by earlier batches that nothing uses; master deletes come from here.
    spare_tx: {table: [[(table, row)] subtree]} transaction rows inserted by earlier batches, with their child rows.
      Used when the initial load has nothing left to delete or update in a table (small datasets, many batches).
    Returns a dict: next_ids, change_ts, inserts, updates, deletes, deleted (this batch's {table: set(pk)}),
    spare and spare_tx (what to keep for later batches, encoded).
    day: the date new rows are dated on (default: one day after the previous batch). Streams pass today's date.
    stream: many small batches in a row (a real-time stream). Once half the initial rows of a table are deleted,
      keep deleting about 10% by taking rows earlier batches inserted, and remember enough of them to do so."""
    rng = random.Random(f"{seed}:{base_target}:{batch}:{records}")
    day = day or model.batch_date(batch)
    change_ts = f"{day.isoformat()}T00:00:00Z"
    extra = {"change_ts": change_ts, "batch_id": batch}
    kept, generated = model.selection(base_target)
    by_id = bool(generated and initial_ids)
    deleted = {k: set(v) for k, v in (deleted or {}).items()}
    spare = decode_rows(model, spare)
    spare_tx = decode_trees(model, spare_tx)
    pk_of = {t.name: t.primary_key[0] for t in model.tables}
    protected = model.protected if generated else model.protected_in(kept)

    def pool(name):
        return range(1, initial_ids[name]) if by_id else [r[pk_of[name]] for r in kept[name]]

    def gone(name):
        return deleted.get(name, set())

    # ----- picks: deletes (roots of subtrees) and updates -----
    want_deletes = round(records * DELETE_SHARE)
    sizes = {n: len(pool(n)) for n in model.deletable}
    total = sum(sizes.values()) or 1
    roots, want_k = {}, {}
    for n in model.deletable:
        room = int(sizes[n] * MAX_DELETED_SHARE) - len(gone(n))
        want_k[n] = max(1, round(want_deletes * sizes[n] / total / (1 + len(model.children.get(n, ())))))
        roots[n] = _pick(rng, pool(n), min(room, want_k[n]), gone(n) | protected[n])

    want_updates = round(records * UPDATE_SHARE)
    upd_pick = {}
    if by_id:
        utables = [n for n in model.transactional
                   if model.data[n] and _changed(model.by_name[n], model.data[n][0], batch, model.data[n]) is not None]
        usizes = {n: initial_ids[n] - 1 for n in utables}
        utotal = sum(usizes.values()) or 1
        for n in utables:
            upd_pick[n] = _pick(rng, range(1, initial_ids[n]), round(want_updates * usizes[n] / utotal),
                                gone(n) | roots.get(n, set()))

    # ----- find the rows: replay a generated base, else read the kept fixture rows -----
    if by_id:
        wanted = defaultdict(set)
        for picks in (roots, upd_pick):
            for n, ids in picks.items():
                wanted[n] |= ids
        found, subtrees = _replay(model, base_target, dict(wanted), roots)
    else:
        found, subtrees = {}, defaultdict(dict)
        kept_by = {n: {r[pk_of[n]]: r for r in rows} for n, rows in kept.items()}
        for n, ids in roots.items():
            for r in kept[n]:
                if r[pk_of[n]] in ids:   # the subtree as the initial load has it (a subset drops some rows)
                    subtrees[n][r[pk_of[n]]] = [(c, kept_by[c][x[pk_of[c]]]) for c, x in model.subtree(n, r)
                                                if x[pk_of[c]] in kept_by[c]]

    # Delete subtrees whose rows are all deletable; skip rows an earlier batch already deleted.
    to_delete = defaultdict(dict)
    for n, ids in roots.items():
        for pk in sorted(ids):
            tree = subtrees.get(n, {}).get(pk)
            if not tree or any(r[pk_of[c]] in protected[c] for c, r in tree):
                continue
            for c, r in tree:
                if r[pk_of[c]] not in gone(c):
                    to_delete[c][r[pk_of[c]]] = r

    # Nothing (or, in a stream, too little) left to delete in a table's initial rows: delete rows an earlier batch
    # inserted, with their children.
    for n in model.deletable:
        trees = spare_tx.get(n, [])
        while len(to_delete.get(n, ())) < (want_k[n] if stream else 1) and trees:
            for c, r in trees.pop(0):
                if r[pk_of[c]] not in gone(c):
                    to_delete[c][r[pk_of[c]]] = r

    def blocked(name, pk):
        return pk in gone(name) or pk in to_delete.get(name, {})

    # ----- updates -----
    updates = 0
    seen = set()
    per_table = defaultdict(int)

    def emit_update(t, r):
        nonlocal updates
        key = (t.name, r[t.primary_key[0]])
        if key in seen or blocked(*key):
            return False
        u = _changed(t, r, batch, model.data[t.name])
        if not u:
            return False
        seen.add(key)
        emit(t.name, {**u, "change_type": "UPDATE", **extra})
        updates += 1
        per_table[t.name] += 1
        return True

    for n in upd_pick:
        for pk in sorted(upd_pick[n]):
            if pk in found.get(n, {}):
                emit_update(model.by_name[n], found[n][pk])
    # At least one update per table, then the rest from the fixture part of the initial load.
    for t in model.tables:
        rows = kept[t.name]
        for _ in range(min(20, len(rows))):
            if per_table[t.name] or emit_update(t, rows[rng.randrange(len(rows))]):
                break
        if not per_table[t.name]:   # nothing left in the initial rows: a row an earlier batch inserted
            for tree in spare_tx.get(t.name, []):
                c, r = tree[-1]
                if emit_update(t, r):
                    tree[-1] = (c, _changed(t, r, batch, model.data[t.name]))
                    break
        if not per_table[t.name]:   # every row left is deleted in this batch: update one first, then delete it
            for pk, r in sorted(to_delete.get(t.name, {}).items()):
                u = _changed(t, r, batch, model.data[t.name])
                if u:
                    emit(t.name, {**u, "change_type": "UPDATE", **extra})
                    updates += 1
                    per_table[t.name] += 1
                    to_delete[t.name][pk] = u
                    break
    candidates = [(model.by_name[name], rows) for name, rows in kept.items()
                  if rows and _changed(model.by_name[name], rows[0], batch, model.data[name]) is not None]
    goal = updates + max(0, min(want_updates - updates, sum(len(r) for _, r in candidates)))
    if candidates and goal > updates:
        weights = [len(rows) for _, rows in candidates]
        tries = 0
        while updates < goal and tries < goal * 5:
            tries += 1
            t, rows = rng.choices(candidates, weights)[0]
            emit_update(t, rows[rng.randrange(len(rows))])

    # ----- deletes: transaction subtrees, then spare master rows from earlier batches -----
    deletes = 0
    deleted_now = defaultdict(set)

    def emit_delete(name, r):
        nonlocal deletes
        emit(name, {**r, "change_type": "DELETE", **extra})
        deleted_now[name].add(r[pk_of[name]])
        deletes += 1

    for n in reversed(model.tables_in_order()):       # child tables first
        for pk in sorted(to_delete.get(n, {})):
            emit_delete(n, to_delete[n][pk])
    master_quota = max(1, round(want_deletes * NEW_MASTER_SHARE * 5 / max(1, len(model.masters))))
    need_same_batch = []
    for n in model.masters:
        rows = spare.get(n, [])
        take, spare[n] = rows[:master_quota], rows[master_quota:]
        for r in take:
            emit_delete(n, r)
        if not take:
            need_same_batch.append(n)
    if progress:
        progress(updates + deletes)

    # ----- inserts -----
    base_masters = None if generated or base_target >= model.total else {
        m: [r[pk_of[m]] for r in kept[m]] for m in model.masters}
    cloner = Cloner(model, next_ids, base_masters, rng, fresh=True,
                    sideways=None if generated or base_target >= model.total else protected)
    inserts = 0
    inserted = defaultdict(int)
    new_master_rows = defaultdict(list)
    want_inserts = max(1, records - updates - deletes)

    trees = {}          # (table, pk) -> [(table, row)] subtree of a row inserted in this batch, children first
    tree_rows = {}

    def emit_insert(name, row):
        inserted[name] += 1
        if name in model.masters:
            new_master_rows[name].append(row)
        else:
            key = (name, row[pk_of[name]])
            trees[key], tree_rows[key] = [(name, row)], row
            c, r = name, row
            while c in model.parent_of:
                p, col = model.parent_of[c]
                parent = (p, r[col])
                if parent not in trees:
                    break
                trees[parent].insert(0, (name, row))
                c, r = p, tree_rows[parent]
        emit(name, {**row, "change_type": "INSERT", **extra})

    # Master rows: at least two per table, so a table whose unique key needs a new master row (an address per customer
    # and type) still finds one for the row deleted at the end of the batch. Master tables stay small: at most about
    # 2% new rows per batch.
    for n in model.masters:
        t = model.by_name[n]
        k = max(2, min(round(want_inserts * NEW_MASTER_SHARE / max(1, len(model.masters))),
                       round(model.counts[n] * 0.02)))
        if n in model.extensions and n in need_same_batch:   # keep one new master row free for the row below
            k = min(k, len(cloner.new_masters[model.extensions[n]]) - 1)
        source = kept[n] or model.data[n]
        for _ in range(k * 3):
            if inserted[n] >= k:
                break
            inserts += cloner.new_master(t, rng.choice(source), emit_insert)
    # Batch 1 (or no spare left): one extra master row that nothing will use, deleted at the end of the batch.
    same_batch = []
    for n in need_same_batch:
        t = model.by_name[n]
        source = kept[n] or model.data[n]
        for _ in range(5):
            before = len(new_master_rows[n])
            if cloner.clone(t, rng.choice(source), 0, emit_insert):
                inserts += 1
                same_batch.append((n, new_master_rows[n][before]))
                break

    def event_rows(e):   # the event rows of the initial load (rows with no parent, for a child table)
        link = model.parent_of.get(e)
        rows = [r for r in kept[e] if not link or r[link[1]] is None]
        return rows or model.event_rows[e]

    event_sources = [(model.by_name[e], event_rows(e)) for e in model.events]

    def clone_event(t, r):
        anchor = _anchor_date(t, r)
        return cloner.clone(t, r, (day - anchor).days if anchor else 0, emit_insert, allow_new_masters=True)

    weights = [len(model.event_rows[t.name]) for t, _ in event_sources]
    while inserts < want_inserts:   # each event table gets its share of the inserts, by size
        t, rows = rng.choices(event_sources, weights)[0]
        inserts += clone_event(t, rows[rng.randrange(len(rows))])
        if progress and inserts % 2000 < 5:
            progress(updates + deletes + inserts)
    # At least one insert in every transaction table.
    for n in model.tables_in_order():
        if n in model.transactional and not inserted[n] and model.sources.get(n):
            e, r = model.sources[n][rng.randrange(len(model.sources[n]))]
            inserts += clone_event(model.by_name[e], r)

    for n, r in same_batch:
        emit_delete(n, r)
    if progress:
        progress(updates + deletes + inserts)

    # Spare master rows for later batches: this batch's new master rows that nothing used.
    same = {(n, r[pk_of[n]]) for n, r in same_batch}
    for n, rows in new_master_rows.items():
        unused = [r for r in rows if r[pk_of[n]] not in cloner.used_new[n] and (n, r[pk_of[n]]) not in same]
        spare[n] = (spare.get(n, []) + unused)[-SPARE_KEEP:]
    by_table = defaultdict(list)
    for (n, pk), tree in trees.items():
        by_table[n].append(tree)
    for n, new in by_table.items():
        per, cap = (max(5, 2 * want_k.get(n, 1)), max(SPARE_KEEP_TX, 4 * want_k.get(n, 1))) if stream else (5, SPARE_KEEP_TX)
        keep = [new[i] for i in sorted(rng.sample(range(len(new)), min(len(new), per)))]
        spare_tx[n] = (spare_tx.get(n, []) + keep)[-cap:]
    return {"next_ids": cloner.next_ids, "change_ts": change_ts, "inserts": inserts, "updates": updates,
            "deletes": deletes, "deleted": dict(deleted_now), "spare": encode_rows(model, spare),
            "spare_tx": encode_trees(model, spare_tx)}
