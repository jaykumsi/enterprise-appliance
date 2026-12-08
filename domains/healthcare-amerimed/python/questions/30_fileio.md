# 30 · File I/O

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/fileio](https://github.com/tinitiateprime/python/tree/main/python-libraries/fileio)

Subtopics: create, write, append, read (whole, line by line, as a list), read and write, rename and remove files, current/change/create/rename/remove directories, list files and folders (also recursively).

Answers run inside an empty temporary folder, so they create every file they need.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### FILE-B01 · Create new file

Create `census.txt` with `open(..., "w")` and write `ICU: 5`. Check it exists with `os.path.exists`.

### FILE-B02 · Write to file

Write every patient name from PATIENTS on its own line in `patients.txt`, then print the file size in bytes.

### FILE-B03 · Read file

Read `patients.txt` (create it first as above) with `.read()` and print the content.

### FILE-B04 · Read file line by line

Read the file line by line with a `for` loop and print each line number and name (strip the newline).

### FILE-B05 · Read file as list of strings

Read all lines into a list with `readlines()` and with `read().splitlines()`. Show the difference (trailing `\n`).

### FILE-B06 · Append to file

Append two new log lines to `audit.log` with mode `"a"` (run the append twice) and print the file.

### FILE-B07 · Current directory

Print the name of the current folder type and show `os.getcwd()` returns an absolute path (`os.path.isabs`).

### FILE-B08 · Create directory

Create a folder `reports` with `os.mkdir` and nested folders `exports/2024/03` with `os.makedirs(..., exist_ok=True)`.

### FILE-B09 · List files and folders

Create three files and one folder, then list the current folder with `os.listdir` (sorted).

### FILE-B10 · Rename file

Create `draft.txt`, rename it to `final.txt` with `os.rename`, and show which names exist.

### FILE-B11 · Remove file

Create `temp.txt`, delete it with `os.remove`, and handle the `FileNotFoundError` when deleting it a second time.

### FILE-B12 · Change directory

Create a folder `ward_icu`, change into it with `os.chdir`, create a file there, change back to `..` and confirm the file path.

### FILE-B13 · Remove directory

Create an empty folder and remove it with `os.rmdir`; then try `os.rmdir` on a non-empty folder and catch the `OSError`.

### FILE-B14 · Rename directory

Create folder `old_reports` with one file, rename it to `reports_2024`, and list the new folder.

### FILE-B15 · Read and write file

Open a file in `"r+"` mode, read its content, go back to the start with `seek(0)` and overwrite the first word.

## Intermediate

### FILE-I01 · pathlib

Redo create/write/read with `pathlib.Path`: `Path("notes") / "101.txt"`, `mkdir(parents=True)`, `write_text`, `read_text`, and print
`name`, `stem`, `suffix` and `parent`.

### FILE-I02 · Write to file

Write one text file per patient into `charts/` named `<id>_<lastname>.txt` with their encounters, then list the folder.

### FILE-I03 · Read file line by line

Write 5 log lines with levels INFO/ERROR, then read the file line by line and count lines per level without loading the whole file.

### FILE-I04 · List files recursively

Create a folder tree with files at several levels and list all `.txt` files recursively with `os.walk` and with `Path.rglob`.

### FILE-I05 · File modes

Show what each mode does on an existing file: `"w"` truncates, `"a"` appends, `"x"` fails if the file exists. Print the content after
each and catch `FileExistsError`.

### FILE-I06 · Encodings

Write the name `"José Müller"` with UTF-8 and read it back with UTF-8 and with `latin-1`. Show the mojibake and the byte length.

### FILE-I07 · Binary files

Write bytes `b"\x89PNG\r\n"` + 10 zero bytes to a file in binary mode and read back the first 4 bytes to detect the file type.

### FILE-I08 · File metadata

Print the size, the modification time type and whether a path is a file or a folder using `os.stat` / `Path.stat()`.

### FILE-I09 · Searching in files

Write each patient record as `id|name|state` lines, then find the lines for patients in TX by scanning the file.

### FILE-I10 · Copy and move

Use `shutil.copy`, `shutil.move` and `shutil.copytree` to back up a reports folder, then remove the original with `shutil.rmtree`.

### FILE-I11 · Temporary files

Use `tempfile.NamedTemporaryFile` and `tempfile.TemporaryDirectory` to write a scratch export and show it is deleted afterwards.

### FILE-I12 · Read large files in chunks

Create a 1 MB file and compute its size by reading it in 64 KB chunks with `iter(lambda: f.read(65536), b"")`. Also compute its
SHA-256 hash.

### FILE-I13 · Rename files

Rename every `*.txt` file in a folder to a dated name `2024-03-01_<old name>` and list the result.

### FILE-I14 · Remove files

Delete all `.tmp` files in a folder tree recursively and report how many were removed.

### FILE-I15 · Line endings and newline

Write text with `newline=""` vs default on your platform and inspect the raw bytes for `\r\n` vs `\n`. Explain why the csv module
asks for `newline=""`.

## Advanced

### FILE-A01 · Atomic writes

Write a file atomically: write to a temp file in the same folder, flush + `os.fsync`, then `os.replace` it over the target, so readers
never see a half-written census file. Simulate a crash during writing and show the old file survived.

### FILE-A02 · Tail a file

Implement `tail(path, n)` that returns the last n lines of a large log file efficiently by reading blocks from the END of the file
(seek backwards), not the whole file. Test on a 10,000-line file.

### FILE-A03 · Folder sync

Write `sync(src, dst)` that copies new or changed files (by size + mtime) from `src` to `dst` recursively and deletes files in `dst`
that no longer exist in `src`. Report actions. Run it twice to show the second run does nothing.

### FILE-A04 · Disk usage report

Write `du(path)` that returns total bytes per top-level subfolder (recursively) and prints a sorted report with human-readable sizes
(B, KB, MB).

### FILE-A05 · File locking (simple)

Implement a simple cross-process lock using an exclusive-create lock file (`open(path, "x")`) with a context manager: acquiring a held lock
raises `TimeoutError` after a few retries. Show nested acquisition failing and release cleaning up.

### FILE-A06 · Log rotation

Implement size-based log rotation: `write_log(line)` appends to `app.log`; when it would exceed 200 bytes, rename `app.log.2`->`.3`,
`.1`->`.2`, `app.log`->`.1` (keep 3 backups) and start a new file. Write 40 lines and list the files with sizes.

### FILE-A07 · Parsing fixed-width files

Write a fixed-width export of CLAIMS (claim_id 8, payer 10, billed 10 right-aligned, status 8), then parse it back with a column spec
list and verify the round trip.

### FILE-A08 · Duplicate finder

Find duplicate files in a folder tree by content: group by size first, then hash only same-size files (SHA-256). Print groups of
duplicates.

### FILE-A09 · Memory-mapped files

Use `mmap` to search a large file for a byte pattern without reading it into memory, and count occurrences of `b"ERROR"`.

### FILE-A10 · Watching a folder

Implement a polling folder watcher: take snapshots `{path: mtime}` of an `inbox` folder before and after changes and report
added, removed and modified files.

### FILE-A11 · Safe paths

Prevent path traversal: write `safe_join(base, user_path)` that resolves the path and raises `PermissionError` if it escapes `base`
(e.g. `"../../etc/passwd"`). Test good and bad paths.

### FILE-A12 · Archive files

Zip all `.txt` reports in a folder (keeping relative paths) with `zipfile`, list the archive and extract one file to a new folder.

### FILE-A13 · Merging files

Merge several daily census CSV files (with the same header) into one file, writing the header once and adding a `source_file` column.
Process files in date order.

### FILE-A14 · Resumable processing

Process a large input file line by line and write progress (the byte offset) to a checkpoint file every 100 lines, so a crashed job can
resume. Simulate a crash at line 250 and resume, proving no line is processed twice.

### FILE-A15 · Permissions and errors

Handle common file errors robustly in `read_report(path)`: missing file, a directory instead of a file, a permission error (simulate with
a stub `open` that raises PermissionError) and a decoding error (invalid UTF-8). Return a clear message for each.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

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
