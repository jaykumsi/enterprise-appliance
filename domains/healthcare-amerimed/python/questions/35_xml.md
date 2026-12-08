# 35 · XML Processing

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/xml](https://github.com/tinitiateprime/python/tree/main/python-libraries/xml)

Subtopics: creating and writing XML (ElementTree), reading XML with DOM (`xml.dom.minidom`) and with SAX (`xml.sax`), plus XPath-style searching with ElementTree.

Several questions use this sample file `patients.xml` (create it first):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<patients hospital="AmeriMed">
  <patient id="101" state="TX"><name>Maria Lopez</name><dob>1984-03-12</dob><insurance>Medicare</insurance></patient>
  <patient id="102" state="NY"><name>James Carter</name><dob>1959-11-02</dob><insurance>Aetna</insurance></patient>
  <patient id="104" state="CA"><name>Robert Chen</name><dob>1975-01-30</dob><insurance>Medicaid</insurance><email/></patient>
</patients>
```

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

## Beginner

### XML-B01 · Parse with ElementTree

Parse `patients.xml` with `xml.etree.ElementTree.parse`, get the root tag and its `hospital` attribute.

### XML-B02 · Iterate elements

Loop over every `<patient>` and print its `id` attribute and `<name>` text.

### XML-B03 · Create and write XML

Create `<ward name="ICU"><bed id="101A"/><bed id="101B"/></ward>` with `ET.Element`/`ET.SubElement` and write it to `ward.xml`.

### XML-B04 · Create and write XML

Convert PROVIDERS to XML (`<providers><provider id=".."><name>..</name><specialty>..</specialty></provider>...`) and print it with
`ET.indent` + `ET.tostring(..., encoding="unicode")`.

### XML-B05 · Parse from string

Parse an XML string with `ET.fromstring` and read the text of `<systolic>` and `<diastolic>`.

### XML-B06 · Read XML using DOM

Parse `patients.xml` with `xml.dom.minidom` and print all `<name>` texts with `getElementsByTagName`.

### XML-B07 · Read XML using DOM

Use minidom to read the `id` attribute of every patient (`getAttribute`).

### XML-B08 · Read XML using SAX

Write a SAX `ContentHandler` that counts `<patient>` start tags in `patients.xml`.

### XML-B09 · find vs findall

Use `find` (first match), `findall` (all matches) and `findtext` with a default for a missing `<phone>` element.

### XML-B10 · Attributes

Print the attribute dict (`.attrib`) of each patient, and add a new attribute `checked="yes"` to the first one.

### XML-B11 · Modify XML

Change Maria Lopez's insurance text to `Aetna` and save the file; re-read it to confirm.

### XML-B12 · Remove elements

Remove the patient with id 104 from the tree and print the remaining ids.

### XML-B13 · Empty elements

Show how `<email/>` is read: its `.text` is None. Print `email or "none"` for every patient (missing element vs empty element).

### XML-B14 · iter

Use `root.iter()` to print every tag name in document order (unique, keep order).

### XML-B15 · Pretty printing

Pretty-print a compact XML string with `minidom.parseString(...).toprettyxml(indent="  ")`.

## Intermediate

### XML-I01 · XML to dicts

Convert `patients.xml` into a list of dicts (`id`, `state`, plus every child element's text) and print it.

### XML-I02 · Dicts to XML

Write CLAIMS to `claims.xml` with each claim as attributes (claim_id, status) and children (payer, billed, paid). Read it back and sum
paid amounts.

### XML-I03 · XPath

Use ElementTree's XPath subset: patients with `state="TX"` (`patient[@state='TX']`), the name of the patient with id 102, and all
`insurance` elements anywhere (`.//insurance`).

### XML-I04 · Read XML using SAX

Write a SAX handler that collects `(id, name)` pairs: remember the current patient id in `startElement`, buffer text in `characters`,
and store the name in `endElement`.

### XML-I05 · DOM manipulation

With minidom, create a new `<patient id="105" state="TX">` with a `<name>` child, append it to the root, and print the resulting
patient count and the new XML element.

### XML-I06 · Namespaces

Parse an HL7 CDA-like XML with a default namespace (`urn:hl7-org:v3`) and find elements using a namespace map `{"hl7": ...}`.

### XML-I07 · Generating with namespaces

Create XML in a namespace using `ET.register_namespace("amr", "https://amerimed.example/ns")` and Clark notation `{uri}tag`. Print it.

### XML-I08 · Mixed content and tail

Explain `.text` and `.tail`: parse `<note>BP <b>high</b> today, recheck <b>tomorrow</b>.</note>` and rebuild the plain text with
`itertext()` and by hand using text/tail.

### XML-I09 · Escaping

Write a note containing `<`, `&` and quotes as element text and attribute value; show ElementTree escapes them automatically and reading
gives back the original text.

### XML-I10 · Aggregation

From a claims XML (write it from CLAIMS) compute totals billed/paid per payer using XPath and a dict.

### XML-I11 · Sorting elements

Sort the `<patient>` elements of `patients.xml` by date of birth and write the sorted document.

### XML-I12 · Parse errors

Catch `ET.ParseError` for malformed XML (`<patient><name>Maria</patient>`) and print the line/column position.

### XML-I13 · Incremental parsing

Parse a large XML file with `ET.iterparse`, handling each `<patient>` on its `end` event and calling `elem.clear()` to free memory.
Generate 10,000 patients first and count those in TX.

### XML-I14 · XML to JSON

Convert `patients.xml` to JSON with numbers and empty elements handled (`id` as int, `<email/>` as null).

### XML-I15 · Positional XPath

Use positional predicates in ElementTree XPath: the first patient (`patient[1]`), the last (`patient[last()]`), and patients that have
an `<email>` child (`patient[email]`).

## Advanced

### XML-A01 · Streaming write with SAX

Write a large XML document with `xml.sax.saxutils.XMLGenerator` (event-based writing: startElement/characters/endElement), which escapes
text for you and never builds a tree. Export all ENCOUNTERS with a note containing `<` and `&`, then parse it back to verify.

### XML-A02 · Generic converter

Write `to_xml(tag, obj)` that recursively converts dicts, lists and scalars to Elements (a list becomes a wrapper element with repeated
`<item>` children, None becomes an empty element with `nil="true"`), and `from_xml` for the reverse. Round-trip a nested patient
document.

### XML-A03 · Security: XXE

Untrusted XML can contain entity expansion attacks ("billion laughs") or external entities. Show that the standard library's expat raises
for a nested-entity bomb only after work; explain in comments why `defusedxml` should be used for untrusted input, and implement a cheap
pre-check rejecting any DOCTYPE/ENTITY declarations.

### XML-A04 · HL7 CDA extraction

Extract a medication list from a CDA-like document with namespaces: each `<substanceAdministration>` has a `<manufacturedMaterial><code
displayName=...>` and a `<doseQuantity value= unit=>`. Return `[(drug, dose, unit)]`.

### XML-A05 · Streaming write

Write a very large XML export (50,000 encounters) without building the whole tree in memory: write the opening tag, then serialise each
element with `ET.tostring` and write it, then the closing tag. Verify by counting with iterparse.

### XML-A06 · SAX state machine

Use SAX to parse a claims XML with nested `<claim><lines><line code= amount=/>...</lines></claim>` and compute the total per claim while
validating that the declared `total` attribute matches the sum of lines.

### XML-A07 · XML diff

Compare two versions of a patient XML element (attributes, child texts) and report additions, removals and changes with simple paths.

### XML-A08 · Templates and transformation

Transform `patients.xml` into an HTML table (an XSLT-like transformation done in Python with ElementTree), escaping text properly, and
write `patients.html`.

### XML-A09 · Merging documents

Merge two patient XML files from different sites, de-duplicating by `id` (the second file wins for conflicting child values), and write a
merged document sorted by id.

### XML-A10 · DOM vs SAX vs iterparse

Benchmark parsing a 20,000-patient XML with minidom (DOM), SAX and `ET.iterparse` by counting patients. Print whether iterparse/SAX beat
minidom (they should) and whether all counts match.

### XML-A11 · Validation without schema

Write structural checks in Python for `patients.xml`: every patient has a unique numeric `id`, a non-empty `<name>`, a valid ISO
`<dob>`, and no unknown child tags. Report problems with element paths (use index-based paths like `patient[3]/dob`).

### XML-A12 · Canonical form and signing

Produce a canonical XML string with `ET.canonicalize` so semantically equal documents (attribute order, whitespace) compare equal; hash
it with SHA-256 for tamper detection.

### XML-A13 · SOAP-style envelope

Build a SOAP-like request envelope with namespaces for an eligibility check (`<soap:Envelope><soap:Body><elig:CheckEligibility>`) and
parse a fake SOAP response to extract `<elig:Eligible>` and `<elig:Copay>`.

### XML-A14 · Round-trip fidelity

Show what ElementTree loses on a round trip (comments, processing instructions, the XML declaration's standalone, attribute quote style)
and use `ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))` to keep comments.

### XML-A15 · Converting CSV to XML

Convert the claims CSV (written from CLAIMS) into XML grouped by payer (`<payer name="..."><claim .../></payer>`), with a `count` and
`total` attribute on each payer computed during conversion.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### XML-E01 · XPath-style searching with namespaces

Real healthcare XML (HL7 CDA, FHIR XML) uses **namespaces**. Parse the document below with ElementTree and, using a
namespace map, return: the patient's name, every observation as `(code, value, unit)`, and only the observations
with `interpretation="H"`. **Trap:** `root.find("patient")` returns `None` because the tag is really
`{urn:hl7-org:v3}patient`.

```python
DOC = '''<ClinicalDocument xmlns="urn:hl7-org:v3" xmlns:am="https://amerimed.example/ext">
  <patient><name><given>Aisha</given><family>Khan</family></name></patient>
  <component>
    <observation code="8867-4" interpretation="H"><value unit="bpm">104</value></observation>
    <observation code="8310-5" interpretation="H"><value unit="degF">101.3</value></observation>
    <observation code="8480-6"><value unit="mmHg">118</value><am:note>seated</am:note></observation>
  </component>
</ClinicalDocument>'''
```

Acceptance checks:

```python
import xml.etree.ElementTree as ET
r = read_cda(DOC)
assert r["name"] == "Aisha Khan"
assert r["obs"] == [("8867-4", 104.0, "bpm"), ("8310-5", 101.3, "degF"), ("8480-6", 118.0, "mmHg")]
assert r["high"] == ["8867-4", "8310-5"] and r["notes"] == ["seated"]
assert ET.fromstring(DOC).find("patient") is None
```

### XML-E02 · Reading XML with SAX (streaming a large file)

A nightly claims feed is a 50,000-claim XML file. Write a `xml.sax.ContentHandler` that streams it and computes, per
payer, the claim count and total paid **without building a tree**, collecting text across multiple `characters()`
calls (SAX may split text). Also count claims whose `<paid>` is missing. Then do the same with
`ElementTree.iterparse`, calling `elem.clear()` to keep memory flat, and prove both give the same totals.

`make_feed(path, n)` writes `<claims>` with one `<claim id="C-i"><payer>...</payer><paid>...</paid></claim>` per
line for `i` in `range(n)`: payer is `["Medicare", "Aetna", "Cigna"][i % 3]`, paid is `i % 100`, and every claim
with `i % 1000 == 0` has no `<paid>` element.

Acceptance checks:

```python
make_feed("feed.xml", 50_000)
a, b = with_sax("feed.xml"), with_iterparse("feed.xml")
assert a == b
assert a["Medicare"] == {"claims": 16667, "paid": 825033.0} and a["missing_paid"] == 50
```

### XML-E03 · Creating and writing XML (round trip with type information)

Write `to_xml(table_name, rows)` that turns a list of dicts (e.g. ENCOUNTERS) into XML where each value keeps its
type: `<charge type="float">180.0</charge>`, `<charge nil="true"/>` for `None`, ints as `type="int"`, and strings
escaped automatically. Pretty-print with `ET.indent`. Write `from_xml(text)` that rebuilds identical dicts.
Prove `from_xml(to_xml(...)) == rows` for ENCOUNTERS and for a row containing `<`, `&` and quotes.

Acceptance checks:

```python
from amerimed import ENCOUNTERS
text = to_xml("encounters", ENCOUNTERS)
assert '<charge nil="true" />' in text and '<charge type="float">180.0</charge>' in text
assert from_xml(text) == ENCOUNTERS
tricky = [{"note": 'BP < 120 & "stable"', "n": 3}]
assert from_xml(to_xml("notes", tricky)) == tricky and "&lt; 120 &amp;" in to_xml("notes", tricky)
```

### XML-E04 · Reading XML with DOM (editing a document in place)

Use `xml.dom.minidom` to **edit** an XML care plan in place: add a `<task>` after the last task, update an attribute
(`status="done"` for the task with `id="t2"`), remove every `<task>` with `status="cancelled"`, and insert a comment.
Then write it out with `toprettyxml` **without** the extra blank lines minidom adds when re-indenting existing text
(strip whitespace-only text nodes first).

```python
PLAN = '''<carePlan patient="101">
  <task id="t1" status="done">HbA1c test</task>
  <task id="t2" status="open">Diet consult</task>
  <task id="t3" status="cancelled">Eye exam</task>
</carePlan>'''
```

Acceptance checks:

```python
out = edit_plan(PLAN)
lines = [l for l in out.splitlines() if l.strip()]
assert lines[1] == '<carePlan patient="101">'
assert '<task id="t2" status="done">Diet consult</task>' in out and "t3" not in out
assert '<task id="t4" status="open">Foot exam</task>' in out and "<!-- edited by nurse ann -->" in out
assert all(l.strip() for l in out.splitlines()[:-1])
```

### XML-E05 · XML security (defusing untrusted XML)

XML from outside AmeriMed is untrusted. Show the **"billion laughs"** entity-expansion attack in a *safe, tiny* form
(3 levels, 10x each = 1,000 copies) and that Python's `xml.etree` expands it. Then write `safe_parse(text)` that
refuses any document containing a `<!DOCTYPE` or `<!ENTITY` declaration **before** parsing (the same rule the
`defusedxml` package enforces), and otherwise parses normally. Mention in a comment that `defusedxml.ElementTree` is the
production choice.

Acceptance checks:

```python
import xml.etree.ElementTree as ET
bomb = make_bomb(levels=3, factor=10)
assert len(ET.fromstring(bomb).text) == 1000 * len("lol")
try:
    safe_parse(bomb); raise AssertionError
except ValueError:
    pass
assert safe_parse("<patient id='101'/>").get("id") == "101"
```
