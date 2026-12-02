# 39 · Apache Avro Files

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/avro](https://github.com/tinitiateprime/python/tree/main/python-libraries/avro)

Subtopics: Avro schemas (records, primitive types, nullable unions, enums, arrays, logical types), writing Avro files, reading Avro files, schema generation and schema evolution. Answers use the `fastavro` library (`pip install fastavro`); the course material uses the `avro` package, whose API is similar (`DataFileWriter`/`DataFileReader`).

Several questions use this **PATIENT_SCHEMA**:

```python
PATIENT_SCHEMA = {
  "type": "record",
  "name": "Patient",
  "namespace": "com.amerimed",
  "fields": [
    {
      "name": "patient_id",
      "type": "int"
    },
    {
      "name": "name",
      "type": "string"
    },
    {
      "name": "dob",
      "type": "string"
    },
    {
      "name": "state",
      "type": "string"
    },
    {
      "name": "insurance",
      "type": "string"
    },
    {
      "name": "email",
      "type": [
        "null",
        "string"
      ],
      "default": null
    }
  ]
}
```

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install fastavro`

## Beginner

### AVRO-B01 · Parse a schema

Parse PATIENT_SCHEMA with `fastavro.parse_schema` and print the record's full name and field names.

### AVRO-B02 · Write an Avro file

Write the patients (only the schema's fields) to `patients.avro` with `fastavro.writer`. Print the file size (> 0).

### AVRO-B03 · Read an Avro file

Read `patients.avro` with `fastavro.reader` and print each patient's id and name.

### AVRO-B04 · Embedded schema

Avro files carry their own schema. Read it from the reader (`reader.writer_schema`) and print the field names.

### AVRO-B05 · Nullable fields

Show that `email` can be None because its type is the union `["null", "string"]`. Count patients with a null email after reading the file.

### AVRO-B06 · Type errors

Try to write a record with `patient_id = "101"` (a string where an int is expected) and catch the error.

### AVRO-B07 · Validate before writing

Use `fastavro.validation.validate(record, schema, raise_errors=False)` to check records before writing; test a good and a bad record.

### AVRO-B08 · Claims schema

Write your own Avro schema for CLAIMS (claim_id string, encounter_id int, payer string, billed double, paid double, status string), write
`claims.avro` and read back the total paid.

### AVRO-B09 · Enums

Use an Avro `enum` type for claim status (`Paid`, `Denied`, `Pending`) and show writing `"Lost"` fails.

### AVRO-B10 · Arrays

Add an `allergies` field of type `{"type": "array", "items": "string"}` to a small patient schema and round-trip two patients.

### AVRO-B11 · In-memory buffers

Write Avro to an `io.BytesIO` buffer instead of a file and read it back; print the number of records.

### AVRO-B12 · Compression codecs

Write the same records with `codec="null"` and `codec="deflate"` and compare sizes (repeat the patients 200 times so compression helps).

### AVRO-B13 · Metadata

Add custom file metadata (`metadata={"source": "AmeriMed EHR", "exported": "2024-04-01"}`) when writing and read it back with
`reader.metadata`.

### AVRO-B14 · Defaults

Show that a field with a `default` can be omitted when the schema is used for reading old data: write records without `email` using a
schema lacking it, then read with PATIENT_SCHEMA as the reader schema.

### AVRO-B15 · Counting records

Count records in an Avro file by block using `fastavro.block_reader` (sum `block.num_records`).

## Intermediate

### AVRO-I01 · Logical types

Use logical types: `dob` as `{"type": "int", "logicalType": "date"}` and `billed` as `{"type": "bytes", "logicalType": "decimal", "precision":
10, "scale": 2}`. Write Python `date`/`Decimal` values and read them back as the same types.

### AVRO-I02 · Timestamps

Store check-in times with `timestamp-millis` and read them back as timezone-aware UTC datetimes.

### AVRO-I03 · Nested records

Define a nested schema: `Encounter` with a nested `Provider` record and an optional nested `Claim` record (union with null). Write ENCOUNTERS
joined with PROVIDERS and CLAIMS, then read and print encounters that have a claim with status Denied.

### AVRO-I04 · Maps

Use an Avro `map` type to store lab results per patient (`{"GLU": 105.0, "A1C": 6.1}`) and read them back.

### AVRO-I05 · Schema generation

Generate an Avro schema automatically from a list of dicts (ENCOUNTERS): map Python types to Avro types and make a field nullable if any value
is None. Write the encounters with the generated schema.

### AVRO-I06 · Appending

Append new records to an existing Avro file (open in `"a+b"` mode and call `writer` with the same schema). Read and count afterwards.

### AVRO-I07 · Schemaless records

Use `schemaless_writer`/`schemaless_reader` to serialize a single record without the file header (as message systems like Kafka do) and compare
the byte size with a full Avro file of one record.

### AVRO-I08 · JSON encoding

Write records with Avro's JSON encoding (`fastavro.json_writer`) so they are human-readable, then read them back with `json_reader`.

### AVRO-I09 · Filtering while reading

Read `patients.avro` and write a new file `tx_patients.avro` containing only TX patients, preserving the original schema.

### AVRO-I10 · Converting CSV to Avro

Convert a CSV export of ENCOUNTERS to Avro with proper types (ints, nullable double for charge), then read the Avro and compare with the original
data.

### AVRO-I11 · Default values in evolution

Add a new field `preferred_language` with default `"en"` to the patient schema (v2). Read v1 data with the v2 reader schema and show the default
is filled in.

### AVRO-I12 · Removing fields

Read v1 data with a reader schema that drops `insurance` and `email` (fields absent from the reader schema are skipped). Print the keys of the
first record.

### AVRO-I13 · Incompatible evolution

Show an incompatible change: reading v1 data with a reader schema that adds a REQUIRED field (no default) fails. Catch the error.

### AVRO-I14 · Aliases

Rename a field from `insurance` to `payer` in the reader schema using `"aliases": ["insurance"]` so old files still map correctly.

### AVRO-I15 · Type promotion

Avro allows promoting `int` -> `long`/`float`/`double` when reading. Write `patient_id` as int and read it with a schema declaring `long`, and
billed written as float read as double.

## Advanced

### AVRO-A01 · Large files

Write 200,000 synthetic encounter records to Avro with deflate compression using a generator (never building the full list), then stream through
the file computing totals per type. Compare the file size with an equivalent CSV.

### AVRO-A02 · Schema registry (simulated)

Simulate a schema registry: store schemas by id in a dict, prefix each schemaless message with a 1-byte magic and 4-byte schema id (Confluent
wire format), and write a consumer that looks up the schema id to decode mixed v1/v2 messages.

### AVRO-A03 · Compatibility checker

Write a simple backward-compatibility checker for record schemas: a new reader schema is compatible with an old writer schema if every new field
either exists in the old schema (same or promotable type) or has a default. Test 3 candidate schemas.

### AVRO-A04 · Partitioned output

Write encounters into partitioned Avro files by month (`year=2024/month=01/part-0.avro`) like a data lake, then read only February by listing
that partition.

### AVRO-A05 · Dead-letter handling

When writing a batch, validate each record first; write valid records to `good.avro` and invalid ones (with the error message) to a JSON Lines
dead-letter file. Use a batch with 2 invalid patients.

### AVRO-A06 · Avro vs JSON vs Parquet-like

Compare Avro (deflate), JSON Lines and gzip'ed JSON Lines for 50,000 claim records: file size and full-read time. Print the ranking by size.

### AVRO-A07 · Recursive schemas

Model a referral chain with a recursive Avro schema (`Referral` has an optional `next` field of type `Referral`). Write a chain 101 -> 102 -> 103
and read it back, walking the chain.

### AVRO-A08 · Union resolution

Use a union of record types (`["Lab", "Vital"]`) for a mixed event stream. Write mixed events and, when reading, use `return_record_name=True`
to know which type each record is.

### AVRO-A09 · Data quality report

Read an Avro file and produce a column profile: for each field, count of nulls, distinct values and min/max for numeric fields, driven by the
embedded writer schema (no hard-coded field names).

### AVRO-A10 · Merging files with different schemas

Merge two Avro files written with v1 and v2 schemas into one output using the v2 schema as the reader schema for both, so all records share the
newest schema.

### AVRO-A11 · Sync markers and corruption

Avro files contain sync markers between blocks so readers can skip damaged blocks. Write 5 small blocks (`sync_interval` small), corrupt bytes in
the middle of the file, and show that reading fails; then recover the records from intact blocks with `block_reader` and a try/except per block.

### AVRO-A12 · Typed objects

Map Avro records to dataclasses automatically: generate a dataclass from an Avro record schema with `dataclasses.make_dataclass` (Avro types ->
Python annotations) and convert every record into an instance.

### AVRO-A13 · Projection performance

Reading with a slim reader schema (only `patient_id` and `state`) should be faster than reading all fields for a large file. Time both on
100,000 records and print whether projection helped (results may vary; Avro is row-oriented, so gains are modest).

### AVRO-A14 · Change data capture

Model change-data-capture events for the patients table in Avro: each event has `op` (enum insert/update/delete), `ts`, `before` and `after`
(both nullable Patient records). Write a stream of events and replay it to rebuild the final table state.

### AVRO-A15 · Documenting schemas

Add `doc` strings to every field of PATIENT_SCHEMA and generate a Markdown data dictionary (field, type, nullable, default, doc) from the schema.
