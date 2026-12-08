# 36 · XML Schema Validation (xmlschema)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/xmlschema](https://github.com/tinitiateprime/python/tree/main/python-libraries/xmlschema)

Subtopics: writing XSD schemas (elements, attributes, simple and complex types, restrictions, occurrence), validating with `xmlschema.XMLSchema`, `is_valid`, `iter_errors`, decoding XML to dicts (`to_dict`) and encoding dicts back to XML.

Most questions use this schema as `patient.xsd`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
  <xs:simpleType name="StateCode">
    <xs:restriction base="xs:string"><xs:pattern value="[A-Z]{2}"/></xs:restriction>
  </xs:simpleType>
  <xs:element name="patients">
    <xs:complexType>
      <xs:sequence>
        <xs:element name="patient" maxOccurs="unbounded">
          <xs:complexType>
            <xs:sequence>
              <xs:element name="name" type="xs:string"/>
              <xs:element name="dob" type="xs:date"/>
              <xs:element name="insurance" type="xs:string"/>
              <xs:element name="email" type="xs:string" minOccurs="0"/>
            </xs:sequence>
            <xs:attribute name="id" type="xs:positiveInteger" use="required"/>
            <xs:attribute name="state" type="StateCode" use="required"/>
          </xs:complexType>
        </xs:element>
      </xs:sequence>
    </xs:complexType>
  </xs:element>
</xs:schema>
```

and this valid document as `patients.xml`:

```xml
<patients>
  <patient id="101" state="TX"><name>Maria Lopez</name><dob>1984-03-12</dob><insurance>Medicare</insurance></patient>
  <patient id="102" state="NY"><name>James Carter</name><dob>1959-11-02</dob><insurance>Aetna</insurance></patient>
</patients>
```

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install xmlschema`

## Beginner

### XSD-B01 · Load a schema

Load `patient.xsd` with `xmlschema.XMLSchema` and print the names of its global elements and types.

### XSD-B02 · is_valid

Check whether `patients.xml` is valid with `schema.is_valid(...)`.

### XSD-B03 · validate

Validate a document where a patient has an invalid date `1984-02-30` using `schema.validate`, catching `xmlschema.XMLSchemaValidationError`.
Print the error's `reason`.

### XSD-B04 · Missing required attribute

Remove the `state` attribute from the first patient and show the validation error.

### XSD-B05 · Pattern restriction

Use a lower-case state `tx`; the `StateCode` pattern `[A-Z]{2}` should reject it. Print `is_valid`.

### XSD-B06 · Element order

`xs:sequence` enforces order. Put `<dob>` before `<name>` in a patient and check validity.

### XSD-B07 · Optional elements

Add an `<email>` to one patient (allowed: `minOccurs="0"`) and confirm the document is still valid.

### XSD-B08 · Validate from string

Validate an XML string directly (not a file) with `schema.is_valid(xml_string)`.

### XSD-B09 · to_dict

Decode `patients.xml` to Python data with `schema.to_dict(...)` and print the first patient's name and dob (note the types).

### XSD-B10 · Attribute types

Use `id="abc"` (not a positive integer) and print the error reason.

### XSD-B11 · Unknown elements

Add an unexpected `<ssn>` element to a patient and check validity.

### XSD-B12 · Schema from string

Build a tiny schema inline from a string (an element `claim` of type `xs:decimal`) and validate `<claim>144.00</claim>` and
`<claim>abc</claim>`.

### XSD-B13 · Built-in types

Write a schema with elements of types `xs:integer`, `xs:boolean`, `xs:date` and `xs:decimal`, then decode a document and print the
Python types produced.

### XSD-B14 · Counting errors

Use `iter_errors` to count all errors in a document with two bad patients (bad date and bad state).

### XSD-B15 · Root element

Validate a document whose root element is `<people>` instead of `<patients>` and print whether it is valid.

## Intermediate

### XSD-I01 · iter_errors details

For every validation error print the element path (`error.path`) and reason, for a document with three different problems.

### XSD-I02 · Enumerations

Write a schema for `<claim>` with an attribute `status` restricted by `xs:enumeration` to Paid/Denied/Pending and validate each claim in
CLAIMS converted to XML.

### XSD-I03 · Numeric restrictions

Restrict systolic blood pressure with `minInclusive`/`maxInclusive` (70-250) and money with `fractionDigits=2`. Validate good and bad values.

### XSD-I04 · Occurrence constraints

Require that each `<encounter>` has between 1 and 3 `<diagnosis>` elements (`minOccurs`/`maxOccurs`). Validate encounters with 0, 2 and 4
diagnoses.

### XSD-I05 · Decoding to JSON

Decode `patients.xml` with `to_dict` and dump it as JSON (convert dates with `default=str`).

### XSD-I06 · Encoding to XML

Encode a Python dict back to XML with `schema.encode(data, path="patients")` (or `xmlschema.from_json`) and print the element as text.

### XSD-I07 · Lazy validation

Validate a large generated document (5,000 patients) with `lazy=True` resources to keep memory low, and count errors (make every 1000th
patient invalid).

### XSD-I08 · Reusable complex types

Define a named complexType `AddressType` (street, city, zip with 5-digit pattern) and reuse it for both `home` and `billing` addresses in a
`<patient>`. Validate a document with a bad billing zip.

### XSD-I09 · Choice

Use `xs:choice` so a payment has either `<card>` or `<insurance>` but not both. Validate three documents.

### XSD-I10 · Default and fixed values

Give an attribute `currency` a `default="USD"` and an element `version` a `fixed="2"`. Decode a document without currency to see the default
filled in, and validate a wrong fixed value.

### XSD-I11 · Validation report

Produce a validation report for several files in a folder (some valid, some not), listing per file: valid or the first 2 errors.

### XSD-I12 · Generating XML then validating

Generate XML for all PATIENTS with ElementTree (patient id/state attributes, name/dob/insurance/email children; skip email when None) and
validate it against `patient.xsd`.

### XSD-I13 · Keys and uniqueness

Add an `xs:unique` constraint on `patient/@id` in the `patients` element and show that duplicate ids are rejected.

### XSD-I14 · Namespaces

Write a schema with a `targetNamespace="https://amerimed.example/claims"` and validate a namespaced claim document; show that the same
document without the namespace is invalid.

### XSD-I15 · Schema introspection

Walk the schema components: for the `patient` element list its child element names, their types and `min_occurs`, plus its attributes.

## Advanced

### XSD-A01 · Schema for claims batch

Write a full XSD for a claims batch: header (batch id, created dateTime, count), claims with id pattern `C-\d{4}`, payer enumeration,
billed/paid decimals >= 0 with 2 fraction digits, and status enum. Generate XML from CLAIMS and validate; then break 3 things and list the
errors.

### XSD-A02 · Round trip with types

Decode an XML document to Python with `to_dict(..., decimal_type=float)` and dates kept as strings, modify the data (add a patient), encode it
back with the schema and re-validate. Show that encoding invalid data raises.

### XSD-A03 · Schema evolution

Version 2 of the patient schema adds an optional `<phone>` and makes `<insurance>` optional. Show v1 documents are valid under v2
(backward compatible) but some v2 documents are invalid under v1.

### XSD-A04 · Assertions (XSD 1.1)

Use XSD 1.1 (`xmlschema.XMLSchema11`) `xs:assert` to require `paid <= billed` inside a claim — a cross-field rule XSD 1.0 cannot express.

### XSD-A05 · Imports and includes

Split a schema into two files: `common.xsd` (simple types StateCode, Money) and `claim.xsd` that `xs:include`s it. Validate a claim
document using the main schema file.

### XSD-A06 · Converting XSD to documentation

Generate a Markdown data dictionary from `patient.xsd` by walking the schema: element/attribute name, type, required/optional, and
restrictions (pattern) where available.

### XSD-A07 · Comparing with JSON Schema

Express the same patient rules in XSD and in JSON Schema, validate equivalent good/bad records in both formats, and show the results agree.

### XSD-A08 · Error translation

Translate low-level XSD errors into business messages for the intake team using a mapping from the failing element/attribute name to a
friendly text; fall back to the raw reason.

### XSD-A09 · Streaming validation

Validate a 20,000-patient file in chunks: use `ET.iterparse` to extract each `<patient>` and validate it against the `patient` element
declaration (`schema.validate(element, path=...)` via `xmlschema.XMLSchema` with a per-patient wrapper), collecting failures without loading
the whole tree.

### XSD-A10 · Generating XSD from samples

Infer a minimal XSD from sample XML: for each child element of `<patient>`, choose `xs:integer`, `xs:date`, `xs:decimal` or `xs:string` from the
sample values, mark it optional if missing in any sample. Validate the samples against the generated schema.

### XSD-A11 · Contract tests

Write contract tests for an XML export function: for a list of edge-case patients (None email, accented names, 1 record, 0 records) generate
XML with ElementTree and assert each export validates against the schema. Print pass/fail per case. (Should 0 records pass?)

### XSD-A12 · Performance

Compare validation speed of building the schema once vs re-loading `patient.xsd` for each of 200 small documents. Print whether caching
the schema object was much faster.

### XSD-A13 · Data conversion pipeline

Build a pipeline: CSV (from PATIENTS) -> validated XML -> decoded dict via schema -> JSON. Reject CSV rows that would produce invalid XML
(validate each row's element individually) and report them.

### XSD-A14 · Derived types

Use type derivation: a base complexType `EncounterType` (id, date) and two extensions `InpatientType` (adds admit/discharge dates) and
`EmergencyType` (adds triage level 1-5). Validate documents that use `xsi:type` to pick the derived type, including an invalid triage level.

### XSD-A15 · Security

Load schemas only from trusted local paths: `xmlschema` can fetch remote schema imports. Show how to restrict it with
`allow="local"` (or `"sandbox"`) and that a schema importing a remote URL is refused.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### XSD-E01 · Identity constraints (xs:key, xs:keyref and xs:unique)

Write an XSD for a `<hospital>` document with `<patients>` and `<encounters>` where: every patient `id` is unique
(`xs:key`), every encounter's `patient` attribute must refer to an existing patient (`xs:keyref`), and encounter ids
are unique (`xs:unique`). Validate a good document and one with a duplicate patient, a dangling reference and a
duplicate encounter id. Return `(problem, constraint_name, value)` tuples parsed from the error reasons, in the
order xmlschema reports them.

Acceptance checks:

```python
import xmlschema
from amerimed import PATIENTS, ENCOUNTERS
schema = xmlschema.XMLSchema(HOSPITAL_XSD)
assert schema.is_valid(build_doc(PATIENTS[:3], ENCOUNTERS[:3]))
bad = build_doc(PATIENTS[:3] + PATIENTS[:1],
                ENCOUNTERS[:3] + [dict(ENCOUNTERS[0], encounter_id=1100, patient_id=999), ENCOUNTERS[1]])
assert constraint_errors(schema, bad) == [("duplicate", "patientKey", "101"), ("duplicate", "encounterId", "1002"),
                                          ("missing", "patientKey", "999")]
```

### XSD-E02 · XSD 1.1 assertions (cross-field rules)

XSD 1.0 cannot compare two fields, but XSD 1.1 can with `xs:assert`. Write an XSD 1.1 schema for `<claim>` (with
child elements `billed`, `paid`, `status`, optional `denialCode`) asserting: `paid le billed`; if `status = 'Denied'`
then `paid = 0` and `denialCode` exists; `status` is an enumeration. Validate with `xmlschema.XMLSchema11` every
CLAIMS row (converted to XML) plus two bad claims, and report which claim ids fail.

Acceptance checks:

```python
import xmlschema
from amerimed import CLAIMS
schema = xmlschema.XMLSchema11(CLAIM_XSD)
bad = [dict(CLAIMS[0], claim_id="C-9001", paid=999.0), dict(CLAIMS[2], claim_id="C-9002", paid=10.0)]
assert failing(schema, CLAIMS + bad) == ["C-5003", "C-5008", "C-9001", "C-9002"]
assert failing(schema, [dict(c, denialCode="CO-97") if c["status"] == "Denied" else c for c in CLAIMS]) == []
```

### XSD-E03 · Decoding XML to dicts (lax mode and round-trip encoding)

Use `schema.decode(xml, validation="lax")` to get **both** the data and the errors from a partly invalid feed of
encounters, keep only the valid encounters, and convert XSD types properly (`xs:date` -> `str` by default, decimal ->
`Decimal`; pass `decimal_type=float`). Then rebuild an XML document from the cleaned dict with `schema.encode` and prove
it is valid. Use the schema and data below.

```python
ENC_XSD = '''<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
  <xs:element name="encounters"><xs:complexType><xs:sequence>
    <xs:element name="encounter" maxOccurs="unbounded"><xs:complexType><xs:sequence>
      <xs:element name="date" type="xs:date"/>
      <xs:element name="charge" type="xs:decimal" minOccurs="0"/>
    </xs:sequence><xs:attribute name="id" type="xs:int" use="required"/></xs:complexType></xs:element>
  </xs:sequence></xs:complexType></xs:element>
</xs:schema>'''
```

The feed contains ENCOUNTERS 1001-1004 (charge omitted when `None`) plus `<encounter id="x9">` with date `2024-02-30`.

Acceptance checks:

```python
import xmlschema
schema = xmlschema.XMLSchema(ENC_XSD)
data, errors = decode_lax(schema, feed)
assert len(errors) == 2
good = clean(data)
assert [e["@id"] for e in good["encounter"]] == [1001, 1002, 1003, 1004]
assert good["encounter"][2]["charge"] == 1250.5
assert schema.is_valid(schema.encode(good))
```

### XSD-E04 · Validating with XMLSchema (error report with line numbers)

Write `xml_report(schema, path)` that validates a **file** and returns a list of
`"line N: /path/to/element: reason"` strings so staff can find each error in an editor. Without `lxml`, xmlschema
errors carry no line numbers, so build your own index of element path -> line with `xml.parsers.expat`
(`CurrentLineNumber` in the start-element handler) and match it to `error.path` (ignore `[1]` indexes when comparing).

Test file `patients.xml`: `<patients>` on line 1, then PATIENTS 101-105 with each patient on five lines
(`<patient id=...>`, `<name>`, `<dob>`, `<state>`, `</patient>`), where patient 3 has dob `25/07/1992`, patient 4 has
state `ca` and patient 5 has id `abc`. Use this schema:

```python
PAT_XSD = '''<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
  <xs:element name="patients"><xs:complexType><xs:sequence>
    <xs:element name="patient" maxOccurs="unbounded"><xs:complexType><xs:sequence>
      <xs:element name="name" type="xs:string"/>
      <xs:element name="dob" type="xs:date"/>
      <xs:element name="state"><xs:simpleType><xs:restriction base="xs:string">
        <xs:pattern value="[A-Z]{2}"/></xs:restriction></xs:simpleType></xs:element>
    </xs:sequence><xs:attribute name="id" type="xs:int" use="required"/></xs:complexType></xs:element>
  </xs:sequence></xs:complexType></xs:element>
</xs:schema>'''
```

Acceptance checks:

```python
import xmlschema
report = xml_report(xmlschema.XMLSchema(PAT_XSD), "patients.xml")
assert [r.split(":")[0] for r in report] == ["line 14", "line 20", "line 22"]
assert "/patients/patient[3]/dob" in report[0] and "/patients/patient[4]/state" in report[1]
```

### XSD-E05 · Schema composition (xs:import with namespaces)

Large schemas are split across files. Create `common.xsd` (target namespace `https://amerimed.example/common`,
defining reusable simple types `StateCode` and `Money`) and `claims.xsd` (target namespace
`https://amerimed.example/claims`) that `xs:import`s it and uses `c:Money` for `billed`/`paid`. Load `claims.xsd` from
disk (so the relative `schemaLocation` resolves), validate a namespaced claims document and show that a negative amount
fails because of the Money type's `minInclusive` restriction (the reason says "greater or equal than").

Acceptance checks:

```python
import xmlschema
from amerimed import CLAIMS
schema = xmlschema.XMLSchema("claims.xsd")
assert schema.is_valid(claims_doc(CLAIMS[:3]))
errors = list(schema.iter_errors(claims_doc([dict(CLAIMS[0], paid=-1)])))
assert len(errors) == 1 and "greater or equal" in errors[0].reason
assert "https://amerimed.example/common" in schema.maps.namespaces
```
