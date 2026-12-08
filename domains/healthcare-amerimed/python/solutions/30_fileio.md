# 30 · File I/O — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/30_fileio.md) · Source: [30_fileio.py](30_fileio.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### FILE-B01 · Create new file

Create `census.txt` with `open(..., "w")` and write `ICU: 5`. Check it exists with `os.path.exists`.

```python
import os
with open("census.txt", "w") as f:
    f.write("ICU: 5\n")
print(os.path.exists("census.txt"))
```

Output:

```text
True
```

### FILE-B02 · Write to file

Write every patient name from PATIENTS on its own line in `patients.txt`, then print the file size in bytes.

```python
import os
from amerimed import PATIENTS
with open("patients.txt", "w", encoding="utf-8") as f:
    for p in PATIENTS:
        f.write(p["name"] + "\n")
print(os.path.getsize("patients.txt"))
```

Output:

```text
107
```

### FILE-B03 · Read file

Read `patients.txt` (create it first as above) with `.read()` and print the content.

```python
from amerimed import PATIENTS
with open("patients.txt", "w") as f:
    f.write("\n".join(p["name"] for p in PATIENTS[:3]) + "\n")
with open("patients.txt") as f:
    print(f.read(), end="")
```

Output:

```text
Maria Lopez
James Carter
Aisha Khan
```

### FILE-B04 · Read file line by line

Read the file line by line with a `for` loop and print each line number and name (strip the newline).

```python
with open("wards.txt", "w") as f:
    f.write("ICU\nER\nPediatrics\n")
with open("wards.txt") as f:
    for n, line in enumerate(f, 1):
        print(n, line.rstrip("\n"))
```

Output:

```text
1 ICU
2 ER
3 Pediatrics
```

### FILE-B05 · Read file as list of strings

Read all lines into a list with `readlines()` and with `read().splitlines()`. Show the difference (trailing `\n`).

```python
with open("wards.txt", "w") as f:
    f.write("ICU\nER\n")
with open("wards.txt") as f:
    a = f.readlines()
with open("wards.txt") as f:
    b = f.read().splitlines()
print(a, b)
```

Output:

```text
['ICU\n', 'ER\n'] ['ICU', 'ER']
```

### FILE-B06 · Append to file

Append two new log lines to `audit.log` with mode `"a"` (run the append twice) and print the file.

```python
for event in ("login nurse01", "view chart 101"):
    with open("audit.log", "a") as f:
        f.write(event + "\n")
print(open("audit.log").read(), end="")
```

Output:

```text
login nurse01
view chart 101
```

### FILE-B07 · Current directory

Print the name of the current folder type and show `os.getcwd()` returns an absolute path (`os.path.isabs`).

```python
import os
print(type(os.getcwd()).__name__, os.path.isabs(os.getcwd()))
```

Output:

```text
str True
```

### FILE-B08 · Create directory

Create a folder `reports` with `os.mkdir` and nested folders `exports/2024/03` with `os.makedirs(..., exist_ok=True)`.

```python
import os
os.mkdir("reports")
os.makedirs("exports/2024/03", exist_ok=True)
print(os.path.isdir("reports"), os.path.isdir("exports/2024/03"))
```

Output:

```text
True True
```

### FILE-B09 · List files and folders

Create three files and one folder, then list the current folder with `os.listdir` (sorted).

```python
import os
for name in ("a.txt", "b.csv", "c.log"):
    open(name, "w").close()
os.mkdir("archive")
print(sorted(os.listdir(".")))
```

Output:

```text
['a.txt', 'archive', 'b.csv', 'c.log']
```

### FILE-B10 · Rename file

Create `draft.txt`, rename it to `final.txt` with `os.rename`, and show which names exist.

```python
import os
open("draft.txt", "w").close()
os.rename("draft.txt", "final.txt")
print(os.path.exists("draft.txt"), os.path.exists("final.txt"))
```

Output:

```text
False True
```

### FILE-B11 · Remove file

Create `temp.txt`, delete it with `os.remove`, and handle the `FileNotFoundError` when deleting it a second time.

```python
import os
open("temp.txt", "w").close()
os.remove("temp.txt")
try:
    os.remove("temp.txt")
except FileNotFoundError:
    print("already deleted")
```

Output:

```text
already deleted
```

### FILE-B12 · Change directory

Create a folder `ward_icu`, change into it with `os.chdir`, create a file there, change back to `..` and confirm the file path.

```python
import os
os.mkdir("ward_icu")
os.chdir("ward_icu")
open("census.txt", "w").close()
os.chdir("..")
print(os.path.exists(os.path.join("ward_icu", "census.txt")))
```

Output:

```text
True
```

### FILE-B13 · Remove directory

Create an empty folder and remove it with `os.rmdir`; then try `os.rmdir` on a non-empty folder and catch the `OSError`.

```python
import os
os.mkdir("empty")
os.rmdir("empty")
os.mkdir("full")
open("full/x.txt", "w").close()
try:
    os.rmdir("full")
except OSError:
    print("cannot remove non-empty folder with rmdir")
print(os.path.exists("empty"))
```

Output:

```text
cannot remove non-empty folder with rmdir
False
```

### FILE-B14 · Rename directory

Create folder `old_reports` with one file, rename it to `reports_2024`, and list the new folder.

```python
import os
os.mkdir("old_reports")
open("old_reports/jan.txt", "w").close()
os.rename("old_reports", "reports_2024")
print(os.listdir("reports_2024"))
```

Output:

```text
['jan.txt']
```

### FILE-B15 · Read and write file

Open a file in `"r+"` mode, read its content, go back to the start with `seek(0)` and overwrite the first word.

```python
with open("status.txt", "w") as f:
    f.write("Open encounter 1010")
with open("status.txt", "r+") as f:
    print(f.read())
    f.seek(0)
    f.write("Done")
print(open("status.txt").read())
```

Output:

```text
Open encounter 1010
Done encounter 1010
```

## Intermediate

### FILE-I01 · pathlib

Redo create/write/read with `pathlib.Path`: `Path("notes") / "101.txt"`, `mkdir(parents=True)`, `write_text`, `read_text`, and print
`name`, `stem`, `suffix` and `parent`.

```python
from pathlib import Path
p = Path("notes") / "101.txt"
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("BP 128/82\n", encoding="utf-8")
print(p.read_text().strip(), p.name, p.stem, p.suffix, p.parent)
```

Output:

```text
BP 128/82 101.txt 101 .txt notes
```

### FILE-I02 · Write to file

Write one text file per patient into `charts/` named `<id>_<lastname>.txt` with their encounters, then list the folder.

```python
from pathlib import Path
from amerimed import ENCOUNTERS, PATIENTS
folder = Path("charts")
folder.mkdir()
for p in PATIENTS:
    lines = [f"{e['date']} {e['type']} {e['status']}" for e in ENCOUNTERS if e["patient_id"] == p["patient_id"]]
    (folder / f"{p['patient_id']}_{p['name'].split()[-1].lower()}.txt").write_text("\n".join(lines) or "no encounters")
print(sorted(f.name for f in folder.iterdir()))
```

Output:

```text
['101_lopez.txt', '102_carter.txt', '103_khan.txt', '104_chen.txt', '105_davis.txt', '106_wilson.txt', '107_rossi.txt', '108_brown.txt']
```

### FILE-I03 · Read file line by line

Write 5 log lines with levels INFO/ERROR, then read the file line by line and count lines per level without loading the whole file.

```python
from collections import Counter
with open("app.log", "w") as f:
    for level in ["INFO", "ERROR", "INFO", "WARN", "ERROR"]:
        f.write(f"2024-03-01 {level} something happened\n")
counts = Counter()
with open("app.log") as f:
    for line in f:
        counts[line.split()[1]] += 1
print(counts)
```

Output:

```text
Counter({'INFO': 2, 'ERROR': 2, 'WARN': 1})
```

### FILE-I04 · List files recursively

Create a folder tree with files at several levels and list all `.txt` files recursively with `os.walk` and with `Path.rglob`.

```python
import os
from pathlib import Path
for path in ("exports/2024/01/a.txt", "exports/2024/02/b.txt", "exports/c.csv", "exports/2024/d.txt"):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).touch()
walked = sorted(os.path.join(root, f).replace("\\", "/") for root, _, files in os.walk("exports") for f in files
                if f.endswith(".txt"))
globbed = sorted(p.as_posix() for p in Path("exports").rglob("*.txt"))
print(walked == globbed, globbed)
```

Output:

```text
True ['exports/2024/01/a.txt', 'exports/2024/02/b.txt', 'exports/2024/d.txt']
```

### FILE-I05 · File modes

Show what each mode does on an existing file: `"w"` truncates, `"a"` appends, `"x"` fails if the file exists. Print the content after
each and catch `FileExistsError`.

```python
with open("f.txt", "w") as f:
    f.write("first\n")
with open("f.txt", "a") as f:
    f.write("second\n")
print(open("f.txt").read().splitlines())
with open("f.txt", "w") as f:
    f.write("replaced\n")
print(open("f.txt").read().splitlines())
try:
    open("f.txt", "x")
except FileExistsError:
    print("x mode: file exists")
```

Output:

```text
['first', 'second']
['replaced']
x mode: file exists
```

### FILE-I06 · Encodings

Write the name `"José Müller"` with UTF-8 and read it back with UTF-8 and with `latin-1`. Show the mojibake and the byte length.

```python
with open("name.txt", "w", encoding="utf-8") as f:
    f.write("José Müller")
print(open("name.txt", encoding="utf-8").read(), "|", open("name.txt", encoding="latin-1").read(),
      "|", len(open("name.txt", "rb").read()))
```

Output:

```text
José Müller | JosÃ© MÃ¼ller | 13
```

### FILE-I07 · Binary files

Write bytes `b"\x89PNG\r\n"` + 10 zero bytes to a file in binary mode and read back the first 4 bytes to detect the file type.

```python
with open("scan.png", "wb") as f:
    f.write(b"\x89PNG\r\n" + bytes(10))
with open("scan.png", "rb") as f:
    header = f.read(4)
print(header, header == b"\x89PNG")
```

Output:

```text
b'\x89PNG' True
```

### FILE-I08 · File metadata

Print the size, the modification time type and whether a path is a file or a folder using `os.stat` / `Path.stat()`.

```python
from pathlib import Path
Path("report.txt").write_text("x" * 1234)
Path("archive").mkdir()
st = Path("report.txt").stat()
print(st.st_size, type(st.st_mtime).__name__, Path("report.txt").is_file(), Path("archive").is_dir())
```

Output:

```text
1234 float True True
```

### FILE-I09 · Searching in files

Write each patient record as `id|name|state` lines, then find the lines for patients in TX by scanning the file.

```python
from amerimed import PATIENTS
with open("patients.psv", "w") as f:
    for p in PATIENTS:
        f.write(f"{p['patient_id']}|{p['name']}|{p['state']}\n")
with open("patients.psv") as f:
    print([line.strip() for line in f if line.rstrip().endswith("|TX")])
```

Output:

```text
['101|Maria Lopez|TX', '105|Emily Davis|TX']
```

### FILE-I10 · Copy and move

Use `shutil.copy`, `shutil.move` and `shutil.copytree` to back up a reports folder, then remove the original with `shutil.rmtree`.

```python
import shutil
from pathlib import Path
Path("reports").mkdir()
Path("reports/jan.txt").write_text("jan")
shutil.copy("reports/jan.txt", "reports/jan_copy.txt")
shutil.move("reports/jan_copy.txt", "jan_moved.txt")
shutil.copytree("reports", "backup/reports")
shutil.rmtree("reports")
print(sorted(p.as_posix() for p in Path(".").rglob("*.txt")))
```

Output:

```text
['backup/reports/jan.txt', 'jan_moved.txt']
```

### FILE-I11 · Temporary files

Use `tempfile.NamedTemporaryFile` and `tempfile.TemporaryDirectory` to write a scratch export and show it is deleted afterwards.

```python
import os
import tempfile
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "export.csv")
    with open(path, "w") as f:
        f.write("id,name\n")
    print("exists inside:", os.path.exists(path))
print("exists after:", os.path.exists(path))
```

Output:

```text
exists inside: True
exists after: False
```

### FILE-I12 · Read large files in chunks

Create a 1 MB file and compute its size by reading it in 64 KB chunks with `iter(lambda: f.read(65536), b"")`. Also compute its
SHA-256 hash.

```python
import hashlib
with open("big.bin", "wb") as f:
    f.write(bytes(range(256)) * 4096)
size, h = 0, hashlib.sha256()
with open("big.bin", "rb") as f:
    for chunk in iter(lambda: f.read(65536), b""):
        size += len(chunk)
        h.update(chunk)
print(size, h.hexdigest()[:16])
```

Output:

```text
1048576 fbbab289f7f94b25
```

### FILE-I13 · Rename files

Rename every `*.txt` file in a folder to a dated name `2024-03-01_<old name>` and list the result.

```python
from pathlib import Path
folder = Path("inbox")
folder.mkdir()
for n in ("labs.txt", "notes.txt", "keep.csv"):
    (folder / n).touch()
for p in folder.glob("*.txt"):
    p.rename(p.with_name(f"2024-03-01_{p.name}"))
print(sorted(p.name for p in folder.iterdir()))
```

Output:

```text
['2024-03-01_labs.txt', '2024-03-01_notes.txt', 'keep.csv']
```

### FILE-I14 · Remove files

Delete all `.tmp` files in a folder tree recursively and report how many were removed.

```python
from pathlib import Path
for path in ("work/a.tmp", "work/b.txt", "work/sub/c.tmp", "work/sub/d.tmp"):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).touch()
removed = 0
for p in Path("work").rglob("*.tmp"):
    p.unlink()
    removed += 1
print(removed, sorted(p.as_posix() for p in Path("work").rglob("*") if p.is_file()))
```

Output:

```text
3 ['work/b.txt']
```

### FILE-I15 · Line endings and newline

Write text with `newline=""` vs default on your platform and inspect the raw bytes for `\r\n` vs `\n`. Explain why the csv module
asks for `newline=""`.

```python
with open("default.txt", "w") as f:
    f.write("a\nb\n")
with open("unix.txt", "w", newline="\n") as f:
    f.write("a\nb\n")
print(open("unix.txt", "rb").read(), b"\r\n" in open("default.txt", "rb").read() or b"\n" in open("default.txt", "rb").read())
```

Output:

```text
b'a\nb\n' True
```

## Advanced

### FILE-A01 · Atomic writes

Write a file atomically: write to a temp file in the same folder, flush + `os.fsync`, then `os.replace` it over the target, so readers
never see a half-written census file. Simulate a crash during writing and show the old file survived.

```python
import os
import tempfile

def atomic_write(path, text, crash=False):
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=folder, suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(text[: len(text) // 2])
            if crash:
                raise RuntimeError("power failure")
            f.write(text[len(text) // 2:])
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)

atomic_write("census.txt", "ICU 5\nER 8\n")
try:
    atomic_write("census.txt", "ICU 6\nER 9\n", crash=True)
except RuntimeError:
    pass
print(open("census.txt").read().splitlines(), [f for f in os.listdir(".") if f.endswith(".tmp")])
```

Output:

```text
['ICU 5', 'ER 8'] []
```

### FILE-A02 · Tail a file

Implement `tail(path, n)` that returns the last n lines of a large log file efficiently by reading blocks from the END of the file
(seek backwards), not the whole file. Test on a 10,000-line file.

```python
import os
with open("big.log", "w") as f:
    for i in range(10_000):
        f.write(f"line {i}\n")

def tail(path, n, block=1024):
    with open(path, "rb") as f:
        f.seek(0, os.SEEK_END)
        end = f.tell()
        data, pos = b"", end
        while pos > 0 and data.count(b"\n") <= n:
            step = min(block, pos)
            pos -= step
            f.seek(pos)
            data = f.read(step) + data
    return [line.decode() for line in data.splitlines()[-n:]]

print(tail("big.log", 3))
```

Output:

```text
['line 9997', 'line 9998', 'line 9999']
```

### FILE-A03 · Folder sync

Write `sync(src, dst)` that copies new or changed files (by size + mtime) from `src` to `dst` recursively and deletes files in `dst`
that no longer exist in `src`. Report actions. Run it twice to show the second run does nothing.

```python
import os
import shutil
from pathlib import Path
for path, text in {"src/a.txt": "A", "src/sub/b.txt": "B"}.items():
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(text)
Path("dst").mkdir()
Path("dst/old.txt").write_text("stale")

def sync(src, dst):
    src, dst, actions = Path(src), Path(dst), []
    for s in src.rglob("*"):
        if s.is_file():
            d = dst / s.relative_to(src)
            if not d.exists() or s.stat().st_size != d.stat().st_size or s.stat().st_mtime > d.stat().st_mtime:
                d.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(s, d)
                actions.append(f"copy {s.relative_to(src).as_posix()}")
    for d in list(dst.rglob("*")):
        if d.is_file() and not (src / d.relative_to(dst)).exists():
            os.remove(d)
            actions.append(f"delete {d.relative_to(dst).as_posix()}")
    return sorted(actions)

print(sync("src", "dst"))
print(sync("src", "dst"))
```

Output:

```text
['copy a.txt', 'copy sub/b.txt', 'delete old.txt']
[]
```

### FILE-A04 · Disk usage report

Write `du(path)` that returns total bytes per top-level subfolder (recursively) and prints a sorted report with human-readable sizes
(B, KB, MB).

```python
from pathlib import Path
sizes = {"exports/a.bin": 5000, "exports/2024/b.bin": 2_000_000, "logs/app.log": 300, "scans/x.bin": 750_000}
for path, n in sizes.items():
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(bytes(n))

def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"

def du(path):
    return {d.name: sum(f.stat().st_size for f in d.rglob("*") if f.is_file()) for d in Path(path).iterdir() if d.is_dir()}

for name, size in sorted(du(".").items(), key=lambda kv: -kv[1]):
    print(f"{name:8} {human(size):>10}")
```

Output:

```text
exports      1.9 MB
scans      732.4 KB
logs        300.0 B
```

### FILE-A05 · File locking (simple)

Implement a simple cross-process lock using an exclusive-create lock file (`open(path, "x")`) with a context manager: acquiring a held lock
raises `TimeoutError` after a few retries. Show nested acquisition failing and release cleaning up.

```python
import os
import time
from contextlib import contextmanager

@contextmanager
def file_lock(path, retries=3, delay=0.01):
    for _ in range(retries):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            time.sleep(delay)
    else:
        raise TimeoutError(f"lock {path} is held")
    try:
        yield
    finally:
        os.close(fd)
        os.remove(path)

with file_lock("census.lock"):
    try:
        with file_lock("census.lock"):
            pass
    except TimeoutError as e:
        print(e)
print("lock released:", not os.path.exists("census.lock"))
```

Output:

```text
lock census.lock is held
lock released: True
```

### FILE-A06 · Log rotation

Implement size-based log rotation: `write_log(line)` appends to `app.log`; when it would exceed 200 bytes, rename `app.log.2`->`.3`,
`.1`->`.2`, `app.log`->`.1` (keep 3 backups) and start a new file. Write 40 lines and list the files with sizes.

```python
import os
MAX, KEEP = 200, 3

def rotate():
    for i in range(KEEP - 1, 0, -1):
        if os.path.exists(f"app.log.{i}"):
            os.replace(f"app.log.{i}", f"app.log.{i + 1}")
    os.replace("app.log", "app.log.1")

def write_log(line):
    if os.path.exists("app.log") and os.path.getsize("app.log") + len(line) + 1 > MAX:
        rotate()
    with open("app.log", "a") as f:
        f.write(line + "\n")

for i in range(40):
    write_log(f"2024-03-01 INFO event {i:02d}")
print(sorted((f, os.path.getsize(f)) for f in os.listdir(".") if f.startswith("app.log")))
```

Output:

```text
[('app.log', 130), ('app.log.1', 182), ('app.log.2', 182), ('app.log.3', 182)]
```

### FILE-A07 · Parsing fixed-width files

Write a fixed-width export of CLAIMS (claim_id 8, payer 10, billed 10 right-aligned, status 8), then parse it back with a column spec
list and verify the round trip.

```python
from amerimed import CLAIMS
spec = [("claim_id", 8, str), ("payer", 10, str), ("billed", 10, float), ("status", 8, str)]
with open("claims.fw", "w") as f:
    for c in CLAIMS:
        f.write(f"{c['claim_id']:<8}{c['payer']:<10}{c['billed']:>10.2f}{c['status']:<8}\n")
rows = []
with open("claims.fw") as f:
    for line in f:
        pos, row = 0, {}
        for name, width, cast in spec:
            row[name] = cast(line[pos:pos + width].strip())
            pos += width
        rows.append(row)
print(rows[0], all(r["billed"] == c["billed"] and r["claim_id"] == c["claim_id"] for r, c in zip(rows, CLAIMS)))
```

Output:

```text
{'claim_id': 'C-5001', 'payer': 'Medicare', 'billed': 180.0, 'status': 'Paid'} True
```

### FILE-A08 · Duplicate finder

Find duplicate files in a folder tree by content: group by size first, then hash only same-size files (SHA-256). Print groups of
duplicates.

```python
import hashlib
from collections import defaultdict
from pathlib import Path
files = {"scans/a.pdf": b"report-101", "scans/b.pdf": b"report-102", "backup/a_copy.pdf": b"report-101",
         "backup/old/a_old.pdf": b"report-101", "scans/c.pdf": b"report-103!"}
for path, data in files.items():
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(data)
by_size = defaultdict(list)
for p in Path(".").rglob("*.pdf"):
    by_size[p.stat().st_size].append(p)
dupes = defaultdict(list)
for same in by_size.values():
    if len(same) > 1:
        for p in same:
            dupes[hashlib.sha256(p.read_bytes()).hexdigest()].append(p.as_posix())
print([sorted(g) for g in dupes.values() if len(g) > 1])
```

Output:

```text
[['backup/a_copy.pdf', 'backup/old/a_old.pdf', 'scans/a.pdf']]
```

### FILE-A09 · Memory-mapped files

Use `mmap` to search a large file for a byte pattern without reading it into memory, and count occurrences of `b"ERROR"`.

```python
import mmap
with open("server.log", "wb") as f:
    for i in range(20_000):
        f.write(b"ERROR timeout\n" if i % 100 == 0 else b"INFO ok\n")
with open("server.log", "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
    count, pos = 0, mm.find(b"ERROR")
    while pos != -1:
        count += 1
        pos = mm.find(b"ERROR", pos + 1)
print(count)
```

Output:

```text
200
```

### FILE-A10 · Watching a folder

Implement a polling folder watcher: take snapshots `{path: mtime}` of an `inbox` folder before and after changes and report
added, removed and modified files.

```python
import os
import time
from pathlib import Path
inbox = Path("inbox")
inbox.mkdir()
(inbox / "a.hl7").write_text("v1")
(inbox / "b.hl7").write_text("v1")

def snapshot():
    return {p.name: p.stat().st_mtime_ns for p in inbox.iterdir()}

before = snapshot()
(inbox / "b.hl7").unlink()
(inbox / "c.hl7").write_text("new")
st = (inbox / "a.hl7").stat()
(inbox / "a.hl7").write_text("v2")
os.utime(inbox / "a.hl7", ns=(st.st_atime_ns, st.st_mtime_ns + 10**9))
time.sleep(0)
after = snapshot()
print("added", sorted(after.keys() - before.keys()), "removed", sorted(before.keys() - after.keys()),
      "modified", sorted(k for k in before.keys() & after.keys() if before[k] != after[k]))
```

Output:

```text
added ['c.hl7'] removed ['b.hl7'] modified ['a.hl7']
```

### FILE-A11 · Safe paths

Prevent path traversal: write `safe_join(base, user_path)` that resolves the path and raises `PermissionError` if it escapes `base`
(e.g. `"../../etc/passwd"`). Test good and bad paths.

```python
from pathlib import Path
Path("uploads").mkdir()

def safe_join(base, user_path):
    base = Path(base).resolve()
    target = (base / user_path).resolve()
    if not target.is_relative_to(base):
        raise PermissionError(f"{user_path!r} escapes {base.name}")
    return target

for p in ("scan_101.pdf", "2024/03/scan.pdf", "../../etc/passwd", "/etc/passwd"):
    try:
        print(p, "->", safe_join("uploads", p).relative_to(Path("uploads").resolve()).as_posix())
    except PermissionError as e:
        print("blocked:", e)
```

Output:

```text
scan_101.pdf -> scan_101.pdf
2024/03/scan.pdf -> 2024/03/scan.pdf
blocked: '../../etc/passwd' escapes uploads
blocked: '/etc/passwd' escapes uploads
```

### FILE-A12 · Archive files

Zip all `.txt` reports in a folder (keeping relative paths) with `zipfile`, list the archive and extract one file to a new folder.

```python
import zipfile
from pathlib import Path
for path in ("reports/jan.txt", "reports/feb.txt", "reports/2024/q1.txt", "reports/skip.csv"):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(path)
with zipfile.ZipFile("reports.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in Path("reports").rglob("*.txt"):
        z.write(p, p.relative_to("reports"))
with zipfile.ZipFile("reports.zip") as z:
    print(sorted(z.namelist()))
    z.extract("2024/q1.txt", "restored")
print(Path("restored/2024/q1.txt").read_text())
```

Output:

```text
['2024/q1.txt', 'feb.txt', 'jan.txt']
reports/2024/q1.txt
```

### FILE-A13 · Merging files

Merge several daily census CSV files (with the same header) into one file, writing the header once and adding a `source_file` column.
Process files in date order.

```python
import csv
from pathlib import Path
Path("daily").mkdir()
for day, rows in {"2024-03-02": [("ICU", 6)], "2024-03-01": [("ICU", 5), ("ER", 8)]}.items():
    with open(f"daily/census_{day}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ward", "count"])
        w.writerows(rows)
with open("census_all.csv", "w", newline="") as out:
    writer = None
    for path in sorted(Path("daily").glob("census_*.csv")):
        with open(path, newline="") as f:
            for row in csv.DictReader(f):
                if writer is None:
                    writer = csv.DictWriter(out, fieldnames=[*row, "source_file"])
                    writer.writeheader()
                writer.writerow({**row, "source_file": path.name})
print(open("census_all.csv").read().splitlines())
```

Output:

```text
['ward,count,source_file', 'ICU,5,census_2024-03-01.csv', 'ER,8,census_2024-03-01.csv', 'ICU,6,census_2024-03-02.csv']
```

### FILE-A14 · Resumable processing

Process a large input file line by line and write progress (the byte offset) to a checkpoint file every 100 lines, so a crashed job can
resume. Simulate a crash at line 250 and resume, proving no line is processed twice.

```python
import os
with open("input.txt", "w") as f:
    for i in range(500):
        f.write(f"claim {i}\n")
processed = []

def run(crash_at=None):
    offset = int(open("checkpoint").read()) if os.path.exists("checkpoint") else 0
    with open("input.txt", "rb") as f:
        f.seek(offset)
        n = 0
        for line in iter(f.readline, b""):
            if crash_at is not None and len(processed) == crash_at:
                raise RuntimeError("crash")
            processed.append(line.decode().strip())
            n += 1
            if n % 100 == 0:
                with open("checkpoint", "w") as c:
                    c.write(str(f.tell()))
    with open("checkpoint", "w") as c:
        c.write(str(os.path.getsize("input.txt")))

try:
    run(crash_at=250)
except RuntimeError:
    processed[:] = processed[:200]  # work after the last checkpoint is redone
run()
print(len(processed), len(set(processed)), processed[-1])
```

Output:

```text
500 500 claim 499
```

### FILE-A15 · Permissions and errors

Handle common file errors robustly in `read_report(path)`: missing file, a directory instead of a file, a permission error (simulate with
a stub `open` that raises PermissionError) and a decoding error (invalid UTF-8). Return a clear message for each.

```python
import builtins
from pathlib import Path
Path("folder").mkdir()
Path("bad.txt").write_bytes(b"\xff\xfe broken")

def read_report(path, opener=builtins.open):
    try:
        with opener(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "missing file"
    except IsADirectoryError:
        return "that is a folder"
    except PermissionError:
        return "permission denied (folder on Windows, or no read rights)"
    except UnicodeDecodeError as e:
        return f"not UTF-8 text (byte {e.start})"

def no_access(*a, **k):
    raise PermissionError

print(read_report("nope.txt"), "|", read_report("folder"), "|", read_report("x.txt", no_access), "|", read_report("bad.txt"))
```

Output:

```text
missing file | permission denied (folder on Windows, or no read rights) | permission denied (folder on Windows, or no read rights) | not UTF-8 text (byte 0)
```

## Expert

### FILE-E01 · Write and rename files (atomic writes)

A crash in the middle of `open(path, "w")` leaves a half-written census file. Write `atomic_write(path, text)` that
writes to a temporary file in the **same folder** (`tempfile.NamedTemporaryFile(delete=False, dir=...)`), flushes and
`os.fsync`s it, then replaces the target with `os.replace` (atomic on the same file system). If writing fails, the old
file must be untouched and the temp file removed. Simulate a failure with a text object whose `__str__` raises halfway.

Acceptance checks:

```python
from pathlib import Path
atomic_write("census.txt", "ICU 2\nER 1\n")
assert Path("census.txt").read_text() == "ICU 2\nER 1\n"
try:
    atomic_write("census.txt", Exploding())
except RuntimeError:
    pass
assert Path("census.txt").read_text() == "ICU 2\nER 1\n"
assert [p.name for p in Path(".").iterdir() if p.name.startswith("census")] == ["census.txt"]
```

```python
import os
import tempfile
from pathlib import Path

def atomic_write(path, text, encoding="utf-8"):
    path = Path(path)
    tmp = tempfile.NamedTemporaryFile("w", encoding=encoding, delete=False, dir=path.parent or ".",
                                      prefix=f".{path.name}.", suffix=".tmp")
    try:
        with tmp:
            for chunk in (str(text),):
                tmp.write(chunk)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp.name, path)
    except BaseException:
        Path(tmp.name).unlink(missing_ok=True)
        raise

class Exploding:
    def __str__(self):
        raise RuntimeError("disk full halfway through")

atomic_write("census.txt", "ICU 2\nER 1\n")
assert Path("census.txt").read_text() == "ICU 2\nER 1\n"
try:
    atomic_write("census.txt", Exploding())
except RuntimeError as e:
    print("RuntimeError:", e)
assert Path("census.txt").read_text() == "ICU 2\nER 1\n"
left = sorted(p.name for p in Path(".").iterdir())
print(left)
assert [p for p in left if "census" in p] == ["census.txt"]
```

Output:

```text
RuntimeError: disk full halfway through
['census.txt']
```

### FILE-E02 · Read line by line (tail and log rotation)

Write `tail(path, n)` that returns the last `n` lines of a large log **without reading the whole file**: seek to the
end in binary mode and read backwards in blocks until enough newlines are found. Then write `rotate(path, keep=3)` that
renames `app.log` -> `app.log.1` -> `app.log.2` ... keeping at most `keep` old files (the oldest is deleted). Create a
200,000-line log to test `tail`.

Acceptance checks:

```python
from pathlib import Path
with open("app.log", "w") as f:
    for i in range(200_000):
        f.write(f"line {i}\n")
assert tail("app.log", 3) == ["line 199997", "line 199998", "line 199999"]
assert tail("app.log", 0) == []
for i in range(5):
    Path("app.log").write_text(f"run {i}\n"); rotate("app.log", keep=3)
assert sorted(p.name for p in Path(".").glob("app.log*")) == ["app.log.1", "app.log.2", "app.log.3"]
assert Path("app.log.1").read_text() == "run 4\n" and Path("app.log.3").read_text() == "run 2\n"
```

```python
import os
from pathlib import Path

def tail(path, n, block=4096):
    if n <= 0:
        return []
    with open(path, "rb") as f:
        f.seek(0, os.SEEK_END)
        pos, data = f.tell(), b""
        while pos > 0 and data.count(b"\n") <= n:
            step = min(block, pos)
            pos -= step
            f.seek(pos)
            data = f.read(step) + data
    return [line.decode() for line in data.splitlines()[-n:]]

def rotate(path, keep=3):
    path = Path(path)
    oldest = path.with_name(f"{path.name}.{keep}")
    oldest.unlink(missing_ok=True)
    for i in range(keep - 1, 0, -1):
        src = path.with_name(f"{path.name}.{i}")
        if src.exists():
            src.replace(path.with_name(f"{path.name}.{i + 1}"))
    if path.exists():
        path.replace(path.with_name(f"{path.name}.1"))

with open("app.log", "w") as f:
    for i in range(200_000):
        f.write(f"line {i}\n")
assert tail("app.log", 3) == ["line 199997", "line 199998", "line 199999"]
assert tail("app.log", 0) == []
print(tail("app.log", 3))
for i in range(5):
    Path("app.log").write_text(f"run {i}\n")
    rotate("app.log", keep=3)
names = sorted(p.name for p in Path(".").glob("app.log*"))
print(names)
assert names == ["app.log.1", "app.log.2", "app.log.3"]
assert Path("app.log.1").read_text() == "run 4\n" and Path("app.log.3").read_text() == "run 2\n"
```

Output:

```text
['line 199997', 'line 199998', 'line 199999']
['app.log.1', 'app.log.2', 'app.log.3']
```

### FILE-E03 · List files and folders recursively (a folder report)

Write `folder_report(root)` that walks a directory tree with `pathlib.Path.rglob` (or `os.walk`) and returns:
total files, total bytes, bytes per extension (sorted by size, largest first), the 3 largest files as relative POSIX
paths, empty folders, and duplicate files (same size **and** same SHA-256 hash). Skip hidden files and folders
(names starting with `.`). Build a test tree of AmeriMed export folders first.

Acceptance checks:

```python
build_tree()          # see the answer for the exact files
r = folder_report("exports")
assert r["files"] == 6 and r["bytes"] == 3000 + 1200 + 1200 + 400 + 150 + 50
assert r["by_ext"] == [(".csv", 3150), (".json", 2800), (".txt", 50)]
assert r["largest"][0] == "2024/01/claims.csv"
assert r["empty_dirs"] == ["2024/03"]
assert r["duplicates"] == [["2024/01/patients.json", "2024/02/patients_copy.json"]]
```

Use this tree (create it from your code):

```text
exports/2024/01/claims.csv          3000 bytes of "a"
exports/2024/01/patients.json       1200 bytes of "b"
exports/2024/02/patients_copy.json  1200 bytes of "b"   (duplicate)
exports/2024/02/vitals.json          400 bytes of "c"
exports/2024/02/notes.csv            150 bytes of "d"
exports/readme.txt                    50 bytes of "e"
exports/2024/03/                    (empty folder)
exports/.cache/tmp.bin               999 bytes (hidden: ignored)
```

```python
import hashlib
from collections import defaultdict
from pathlib import Path

def build_tree():
    files = {"exports/2024/01/claims.csv": "a" * 3000, "exports/2024/01/patients.json": "b" * 1200,
             "exports/2024/02/patients_copy.json": "b" * 1200, "exports/2024/02/vitals.json": "c" * 400,
             "exports/2024/02/notes.csv": "d" * 150, "exports/readme.txt": "e" * 50,
             "exports/.cache/tmp.bin": "x" * 999}
    for name, text in files.items():
        Path(name).parent.mkdir(parents=True, exist_ok=True)
        Path(name).write_text(text)
    Path("exports/2024/03").mkdir(parents=True, exist_ok=True)

def hidden(path, root):
    return any(part.startswith(".") for part in path.relative_to(root).parts)

def folder_report(root):
    root = Path(root)
    files = [p for p in root.rglob("*") if p.is_file() and not hidden(p, root)]
    rel = lambda p: p.relative_to(root).as_posix()  # noqa: E731
    by_ext = defaultdict(int)
    for p in files:
        by_ext[p.suffix] += p.stat().st_size
    groups = defaultdict(list)
    for p in files:
        groups[(p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest())].append(rel(p))
    dirs = [d for d in root.rglob("*") if d.is_dir() and not hidden(d, root)]
    return {"files": len(files), "bytes": sum(p.stat().st_size for p in files),
            "by_ext": sorted(by_ext.items(), key=lambda kv: -kv[1]),
            "largest": [rel(p) for p in sorted(files, key=lambda p: -p.stat().st_size)[:3]],
            "empty_dirs": sorted(rel(d) for d in dirs if not any(d.iterdir())),
            "duplicates": sorted(sorted(g) for g in groups.values() if len(g) > 1)}

build_tree()
r = folder_report("exports")
for k, v in r.items():
    print(f"{k:11} {v}")
assert r["files"] == 6 and r["bytes"] == 3000 + 1200 + 1200 + 400 + 150 + 50
assert r["by_ext"] == [(".csv", 3150), (".json", 2800), (".txt", 50)]
assert r["largest"][0] == "2024/01/claims.csv"
assert r["empty_dirs"] == ["2024/03"]
assert r["duplicates"] == [["2024/01/patients.json", "2024/02/patients_copy.json"]]
```

Output:

```text
files       6
bytes       6000
by_ext      [('.csv', 3150), ('.json', 2800), ('.txt', 50)]
largest     ['2024/01/claims.csv', '2024/01/patients.json', '2024/02/patients_copy.json']
empty_dirs  ['2024/03']
duplicates  [['2024/01/patients.json', '2024/02/patients_copy.json']]
```

### FILE-E04 · Read and write (in-place update with r+ and seek)

A fixed-width bed file has one 20-byte record per bed: ward (6, left-aligned), bed (3 digits), patient id (4, right-aligned), a space, status (5,
left-aligned) and `\n`, for example `ICU   001 101 OCC  \n`. Write `update_bed(path, ward, bed, patient, status)` that finds the record, seeks to it and
overwrites **only that record** in place (`"r+b"` mode, `seek`, `write`), without rewriting the file. Raise `KeyError` if
the bed does not exist and `ValueError` if a field is too long. Prove the file size and the other records are
unchanged.

Acceptance checks:

```python
from pathlib import Path
make_beds("beds.dat")
before = Path("beds.dat").read_bytes()
update_bed("beds.dat", "ER", 2, 104, "OCC")
after = Path("beds.dat").read_bytes()
assert len(after) == len(before) == 6 * 20
assert after[20 * 4:20 * 5] == b"ER    002 104 OCC  \n"
assert after[:80] == before[:80] and after[100:] == before[100:]
for bad in (lambda: update_bed("beds.dat", "ER", 9, 1, "OCC"), lambda: update_bed("beds.dat", "ER", 1, 1, "OCCUPIED")):
    try:
        bad(); raise AssertionError
    except (KeyError, ValueError):
        pass
```

`make_beds` writes beds ICU 001-003 and ER 001-003 in that order, all `FREE` with patient `-`.

```python
from pathlib import Path

WIDTHS = (6, 3, 4, 5)
SIZE = sum(WIDTHS) + 2  # plus the separator space and the newline

def record(ward, bed, patient, status):
    ward, bed, patient = str(ward), f"{bed:03d}", str(patient)
    for v, w in zip((ward, bed, patient, status), WIDTHS):
        if len(v) > w:
            raise ValueError(f"{v!r} is longer than {w}")
    return f"{ward:<6}{bed}{patient:>4} {status:<5}\n".encode("ascii")

def make_beds(path):
    with open(path, "wb") as f:
        for ward in ("ICU", "ER"):
            for bed in (1, 2, 3):
                f.write(record(ward, bed, "-", "FREE"))

def update_bed(path, ward, bed, patient, status):
    new = record(ward, bed, patient, status)
    key = f"{ward:<6}{bed:03d}".encode()
    with open(path, "r+b") as f:
        offset = 0
        while chunk := f.read(SIZE):
            if chunk.startswith(key):
                f.seek(offset)
                f.write(new)
                return offset
            offset += SIZE
    raise KeyError(f"{ward} bed {bed} not found")

make_beds("beds.dat")
before = Path("beds.dat").read_bytes()
print(update_bed("beds.dat", "ER", 2, 104, "OCC"))
after = Path("beds.dat").read_bytes()
assert len(after) == len(before) == 6 * 20
assert after[20 * 4:20 * 5] == b"ER    002 104 OCC  \n"
assert after[:80] == before[:80] and after[100:] == before[100:]
for bad in (lambda: update_bed("beds.dat", "ER", 9, 1, "OCC"), lambda: update_bed("beds.dat", "ER", 1, 1, "OCCUPIED")):
    try:
        bad()
        raise AssertionError
    except (KeyError, ValueError) as e:
        print(type(e).__name__, e)
print(after.decode())
```

Output:

```text
80
KeyError 'ER bed 9 not found'
ValueError 'OCCUPIED' is longer than 5
ICU   001   - FREE 
ICU   002   - FREE 
ICU   003   - FREE 
ER    001   - FREE 
ER    002 104 OCC  
ER    003   - FREE
```

### FILE-E05 · Create, change and remove directories (safe cleanup)

Write `archive_month(root, month, archive_root)` that moves every file under `root/<month>/` (e.g. `2024-01`) into
`archive_root/<year>/<month>/`, keeping sub-folder structure, refusing to overwrite an existing archived file (raise
`FileExistsError` **before** moving anything), then removes the now-empty source folders bottom-up. Guard against
path traversal: a `month` like `"../etc"` must raise `ValueError`. Return the list of moved relative paths.

Acceptance checks:

```python
from pathlib import Path
for name in ["data/2024-01/claims.csv", "data/2024-01/er/vitals.csv", "data/2024-02/claims.csv"]:
    Path(name).parent.mkdir(parents=True, exist_ok=True); Path(name).write_text(name)
moved = archive_month("data", "2024-01", "archive")
assert moved == ["claims.csv", "er/vitals.csv"]
assert Path("archive/2024/2024-01/er/vitals.csv").read_text() == "data/2024-01/er/vitals.csv"
assert not Path("data/2024-01").exists() and Path("data/2024-02/claims.csv").exists()
try:
    archive_month("data", "../etc", "archive"); raise AssertionError
except ValueError:
    pass
```

```python
import re
import shutil
from pathlib import Path

def archive_month(root, month, archive_root):
    if not re.fullmatch(r"\d{4}-\d{2}", month):
        raise ValueError(f"bad month {month!r}")
    src = Path(root, month).resolve()
    if Path(root).resolve() not in src.parents:
        raise ValueError("path escapes the data folder")
    dest = Path(archive_root, month[:4], month)
    files = sorted(p for p in src.rglob("*") if p.is_file())
    plan = [(p, dest / p.relative_to(src)) for p in files]
    clashes = [str(d) for _, d in plan if d.exists()]
    if clashes:
        raise FileExistsError(f"already archived: {clashes}")
    for s, d in plan:
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(s, d)
    for folder in sorted((p for p in src.rglob("*") if p.is_dir()), key=lambda p: -len(p.parts)):
        folder.rmdir()  # fails loudly if something unexpected is left
    src.rmdir()
    return [p.relative_to(src).as_posix() for p in files]

for name in ["data/2024-01/claims.csv", "data/2024-01/er/vitals.csv", "data/2024-02/claims.csv"]:
    Path(name).parent.mkdir(parents=True, exist_ok=True)
    Path(name).write_text(name)
moved = archive_month("data", "2024-01", "archive")
print(moved)
assert moved == ["claims.csv", "er/vitals.csv"]
assert Path("archive/2024/2024-01/er/vitals.csv").read_text() == "data/2024-01/er/vitals.csv"
assert not Path("data/2024-01").exists() and Path("data/2024-02/claims.csv").exists()
try:
    archive_month("data", "../etc", "archive")
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
Path("data/2024-03").mkdir()
Path("data/2024-03/claims.csv").write_text("x")
Path("archive/2024/2024-03").mkdir(parents=True)
Path("archive/2024/2024-03/claims.csv").write_text("old")
try:
    archive_month("data", "2024-03", "archive")
except FileExistsError as e:
    print("FileExistsError: nothing moved;", Path("data/2024-03/claims.csv").exists())
```

Output:

```text
['claims.csv', 'er/vitals.csv']
ValueError: bad month '../etc'
FileExistsError: nothing moved; True
```
