"""Write a company's full source system as a Python data module for the Python assignments.

    python domains/full_model/python_data.py healthcare-amerimed <out_dir> [module_name] [company name]

Reads sql/full/schema_solution.sql and data_setup.sql and writes <module_name>.py (default: <prefix>_full.py)
with one list of dicts per table: TABLE names in UPPER_SNAKE_CASE, columns in snake_case.
Decimals become float, bit becomes bool, dates stay ISO strings ('2024-01-31'), timestamps become
'2024-01-31T09:15:00' (datetime.fromisoformat reads them), NULL becomes None.
"""
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'enterprise-appliance-docker' / 'control-tower-api'))
DOMAINS = HERE.parent
import tsql  # noqa: E402


def snake(name):
    s = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1_\2', name)
    return re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', s).lower()


def value(v, ctype):
    if v is None:
        return None
    if isinstance(v, Decimal):
        return float(v)
    if ctype == 'bit':
        return bool(v)
    if ctype in ('datetime', 'datetime2', 'smalldatetime') and isinstance(v, str):
        return v.split('.')[0]
    if ctype == 'datetimeoffset' and isinstance(v, str):
        m = re.match(r'([^.+]+)(?:\.\d+)?(.*)', v)
        return m.group(1) + m.group(2)
    return v


def literal(v):
    return json.dumps(v, ensure_ascii=False) if isinstance(v, str) else repr(v)


def write(folder, out_dir, module=None, company=None):
    d = DOMAINS / folder / 'sql' / 'full'
    model = json.loads((d / 'model.json').read_text(encoding='utf-8'))
    tables = tsql.parse_schema((d / 'schema_solution.sql').read_text(encoding='utf-8'))
    data = tsql.parse_data((d / 'data_setup.sql').read_text(encoding='utf-8'), tables)
    purpose = {t['name']: t.get('purpose', '') for t in model['tables']}
    module = module or f"{folder.split('-', 1)[1].split('-')[0]}_full"

    lines = [f'"""{company or model["title"]}: the full source system, as Python data.', '',
             f'Copy this file next to your answer files and use:  from {module} import *',
             'Every table is a list of dicts (one dict per row). Column names are snake_case versions of the SQL',
             'Server columns. Money and measurements are float, flags are bool, dates are ISO strings',
             "('2024-01-31') and timestamps are ISO strings ('2024-01-31T09:15:00') that",
             'datetime.fromisoformat() reads. Missing values are None. Treat the data as read-only.', '',
             'Tables (rows): columns']
    for t in tables:
        lines.append(f'    {snake(t.name).upper()} ({len(data[t.name])}): ' + ', '.join(snake(c.name) for c in t.columns))
        if purpose.get(t.name):
            lines.append(f'        {purpose[t.name]}')
    lines += ['"""', '']
    for t in tables:
        name = snake(t.name).upper()
        lines.append(f'# {t.name}: {len(data[t.name])} rows')
        lines.append(f'{name} = [')
        for row in data[t.name]:
            items = ', '.join(f'"{snake(c.name)}": {literal(value(row[c.name], c.type))}' for c in t.columns)
            lines.append(f'    {{{items}}},')
        lines += [']', '']
    out = Path(out_dir) / f'{module}.py'
    out.write_text('\n'.join(lines), encoding='utf-8')
    return out, {snake(t.name).upper(): len(data[t.name]) for t in tables}


if __name__ == '__main__':
    path, counts = write(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None,
                        sys.argv[4] if len(sys.argv) > 4 else None)
    print(path.name, sum(counts.values()), 'rows in', len(counts), 'tables')
