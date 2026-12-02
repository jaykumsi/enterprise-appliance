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
