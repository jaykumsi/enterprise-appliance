# 35 · XML Processing — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/35_xml.md) · Source: [35_xml.py](35_xml.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
PATIENTS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<patients hospital="AmeriMed">
  <patient id="101" state="TX"><name>Maria Lopez</name><dob>1984-03-12</dob><insurance>Medicare</insurance></patient>
  <patient id="102" state="NY"><name>James Carter</name><dob>1959-11-02</dob><insurance>Aetna</insurance></patient>
  <patient id="104" state="CA"><name>Robert Chen</name><dob>1975-01-30</dob><insurance>Medicaid</insurance><email/></patient>
</patients>"""


def _write_sample(path="patients.xml"):
    with open(path, "w", encoding="utf-8") as f:
        f.write(PATIENTS_XML)
    return path
```

## Beginner

### XML-B01 · Parse with ElementTree

Parse `patients.xml` with `xml.etree.ElementTree.parse`, get the root tag and its `hospital` attribute.

```python
import xml.etree.ElementTree as ET
_write_sample()
root = ET.parse("patients.xml").getroot()
print(root.tag, root.get("hospital"))
```

Output:

```text
patients AmeriMed
```

### XML-B02 · Iterate elements

Loop over every `<patient>` and print its `id` attribute and `<name>` text.

```python
import xml.etree.ElementTree as ET
root = ET.parse(_write_sample()).getroot()
for p in root.findall("patient"):
    print(p.get("id"), p.findtext("name"))
```

Output:

```text
101 Maria Lopez
102 James Carter
104 Robert Chen
```

### XML-B03 · Create and write XML

Create `<ward name="ICU"><bed id="101A"/><bed id="101B"/></ward>` with `ET.Element`/`ET.SubElement` and write it to `ward.xml`.

```python
import xml.etree.ElementTree as ET
ward = ET.Element("ward", name="ICU")
for bed in ("101A", "101B"):
    ET.SubElement(ward, "bed", id=bed)
ET.ElementTree(ward).write("ward.xml", encoding="utf-8", xml_declaration=True)
print(open("ward.xml", encoding="utf-8").read())
```

Output:

```text
<?xml version='1.0' encoding='utf-8'?>
<ward name="ICU"><bed id="101A" /><bed id="101B" /></ward>
```

### XML-B04 · Create and write XML

Convert PROVIDERS to XML (`<providers><provider id=".."><name>..</name><specialty>..</specialty></provider>...`) and print it with
`ET.indent` + `ET.tostring(..., encoding="unicode")`.

```python
import xml.etree.ElementTree as ET
from amerimed import PROVIDERS
root = ET.Element("providers")
for p in PROVIDERS:
    el = ET.SubElement(root, "provider", id=str(p["provider_id"]))
    ET.SubElement(el, "name").text = p["name"]
    ET.SubElement(el, "specialty").text = p["specialty"]
ET.indent(root)
print(ET.tostring(root, encoding="unicode"))
```

Output:

```text
<providers>
  <provider id="1">
    <name>Dr. Priya Nair</name>
    <specialty>Cardiology</specialty>
  </provider>
  <provider id="2">
    <name>Dr. Thomas Reed</name>
    <specialty>Family Medicine</specialty>
  </provider>
  <provider id="3">
    <name>Dr. Laura Kim</name>
    <specialty>Emergency</specialty>
  </provider>
  <provider id="4">
    <name>Dr. Samuel Ortiz</name>
    <specialty>Orthopedics</specialty>
  </provider>
</providers>
```

### XML-B05 · Parse from string

Parse an XML string with `ET.fromstring` and read the text of `<systolic>` and `<diastolic>`.

```python
import xml.etree.ElementTree as ET
v = ET.fromstring("<vitals pid='101'><systolic>128</systolic><diastolic>82</diastolic></vitals>")
print(v.get("pid"), int(v.findtext("systolic")), int(v.findtext("diastolic")))
```

Output:

```text
101 128 82
```

### XML-B06 · Read XML using DOM

Parse `patients.xml` with `xml.dom.minidom` and print all `<name>` texts with `getElementsByTagName`.

```python
from xml.dom import minidom
doc = minidom.parse(_write_sample())
print([n.firstChild.data for n in doc.getElementsByTagName("name")])
```

Output:

```text
['Maria Lopez', 'James Carter', 'Robert Chen']
```

### XML-B07 · Read XML using DOM

Use minidom to read the `id` attribute of every patient (`getAttribute`).

```python
from xml.dom import minidom
doc = minidom.parse(_write_sample())
print([p.getAttribute("id") for p in doc.getElementsByTagName("patient")])
```

Output:

```text
['101', '102', '104']
```

### XML-B08 · Read XML using SAX

Write a SAX `ContentHandler` that counts `<patient>` start tags in `patients.xml`.

```python
import xml.sax

class Counter(xml.sax.ContentHandler):
    def __init__(self):
        super().__init__()
        self.count = 0

    def startElement(self, name, attrs):
        if name == "patient":
            self.count += 1

handler = Counter()
xml.sax.parse(_write_sample(), handler)
print(handler.count)
```

Output:

```text
3
```

### XML-B09 · find vs findall

Use `find` (first match), `findall` (all matches) and `findtext` with a default for a missing `<phone>` element.

```python
import xml.etree.ElementTree as ET
root = ET.parse(_write_sample()).getroot()
first = root.find("patient")
print(first.get("id"), len(root.findall("patient")), first.findtext("phone", default="n/a"))
```

Output:

```text
101 3 n/a
```

### XML-B10 · Attributes

Print the attribute dict (`.attrib`) of each patient, and add a new attribute `checked="yes"` to the first one.

```python
import xml.etree.ElementTree as ET
root = ET.parse(_write_sample()).getroot()
print([p.attrib for p in root])
root[0].set("checked", "yes")
print(root[0].attrib)
```

Output:

```text
[{'id': '101', 'state': 'TX'}, {'id': '102', 'state': 'NY'}, {'id': '104', 'state': 'CA'}]
{'id': '101', 'state': 'TX', 'checked': 'yes'}
```

### XML-B11 · Modify XML

Change Maria Lopez's insurance text to `Aetna` and save the file; re-read it to confirm.

```python
import xml.etree.ElementTree as ET
tree = ET.parse(_write_sample())
for p in tree.getroot().iter("patient"):
    if p.get("id") == "101":
        p.find("insurance").text = "Aetna"
tree.write("patients.xml", encoding="utf-8")
print(ET.parse("patients.xml").getroot().find("patient/insurance").text)
```

Output:

```text
Aetna
```

### XML-B12 · Remove elements

Remove the patient with id 104 from the tree and print the remaining ids.

```python
import xml.etree.ElementTree as ET
root = ET.parse(_write_sample()).getroot()
for p in root.findall("patient"):
    if p.get("id") == "104":
        root.remove(p)
print([p.get("id") for p in root])
```

Output:

```text
['101', '102']
```

### XML-B13 · Empty elements

Show how `<email/>` is read: its `.text` is None. Print `email or "none"` for every patient (missing element vs empty element).

```python
import xml.etree.ElementTree as ET
root = ET.parse(_write_sample()).getroot()
for p in root:
    el = p.find("email")
    print(p.get("id"), "missing" if el is None else el.text or "empty element")
```

Output:

```text
101 missing
102 missing
104 empty element
```

### XML-B14 · iter

Use `root.iter()` to print every tag name in document order (unique, keep order).

```python
import xml.etree.ElementTree as ET
root = ET.parse(_write_sample()).getroot()
print(list(dict.fromkeys(el.tag for el in root.iter())))
```

Output:

```text
['patients', 'patient', 'name', 'dob', 'insurance', 'email']
```

### XML-B15 · Pretty printing

Pretty-print a compact XML string with `minidom.parseString(...).toprettyxml(indent="  ")`.

```python
from xml.dom import minidom
print(minidom.parseString("<claim id='C-5001'><payer>Medicare</payer><paid>144.00</paid></claim>").toprettyxml(indent="  "))
```

Output:

```text
<?xml version="1.0" ?>
<claim id="C-5001">
  <payer>Medicare</payer>
  <paid>144.00</paid>
</claim>
```

## Intermediate

### XML-I01 · XML to dicts

Convert `patients.xml` into a list of dicts (`id`, `state`, plus every child element's text) and print it.

```python
import xml.etree.ElementTree as ET
root = ET.parse(_write_sample()).getroot()
print([{**p.attrib, **{c.tag: c.text for c in p}} for p in root])
```

Output:

```text
[{'id': '101', 'state': 'TX', 'name': 'Maria Lopez', 'dob': '1984-03-12', 'insurance': 'Medicare'}, {'id': '102', 'state': 'NY', 'name': 'James Carter', 'dob': '1959-11-02', 'insurance': 'Aetna'}, {'id': '104', 'state': 'CA', 'name': 'Robert Chen', 'dob': '1975-01-30', 'insurance': 'Medicaid', 'email': None}]
```

### XML-I02 · Dicts to XML

Write CLAIMS to `claims.xml` with each claim as attributes (claim_id, status) and children (payer, billed, paid). Read it back and sum
paid amounts.

```python
import xml.etree.ElementTree as ET
from amerimed import CLAIMS
root = ET.Element("claims")
for c in CLAIMS:
    el = ET.SubElement(root, "claim", claim_id=c["claim_id"], status=c["status"])
    for k in ("payer", "billed", "paid"):
        ET.SubElement(el, k).text = str(c[k])
ET.ElementTree(root).write("claims.xml")
print(sum(float(c.findtext("paid")) for c in ET.parse("claims.xml").getroot()))
```

Output:

```text
7060.0
```

### XML-I03 · XPath

Use ElementTree's XPath subset: patients with `state="TX"` (`patient[@state='TX']`), the name of the patient with id 102, and all
`insurance` elements anywhere (`.//insurance`).

```python
import xml.etree.ElementTree as ET
root = ET.parse(_write_sample()).getroot()
print([p.findtext("name") for p in root.findall("patient[@state='TX']")])
print(root.find("patient[@id='102']/name").text)
print([i.text for i in root.findall(".//insurance")])
```

Output:

```text
['Maria Lopez']
James Carter
['Medicare', 'Aetna', 'Medicaid']
```

### XML-I04 · Read XML using SAX

Write a SAX handler that collects `(id, name)` pairs: remember the current patient id in `startElement`, buffer text in `characters`,
and store the name in `endElement`.

```python
import xml.sax

class Names(xml.sax.ContentHandler):
    def __init__(self):
        super().__init__()
        self.current_id, self.buf, self.in_name, self.rows = None, "", False, []

    def startElement(self, name, attrs):
        if name == "patient":
            self.current_id = attrs.get("id")
        elif name == "name":
            self.in_name, self.buf = True, ""

    def characters(self, content):
        if self.in_name:
            self.buf += content

    def endElement(self, name):
        if name == "name":
            self.rows.append((self.current_id, self.buf))
            self.in_name = False

h = Names()
xml.sax.parse(_write_sample(), h)
print(h.rows)
```

Output:

```text
[('101', 'Maria Lopez'), ('102', 'James Carter'), ('104', 'Robert Chen')]
```

### XML-I05 · DOM manipulation

With minidom, create a new `<patient id="105" state="TX">` with a `<name>` child, append it to the root, and print the resulting
patient count and the new XML element.

```python
from xml.dom import minidom
doc = minidom.parse(_write_sample())
p = doc.createElement("patient")
p.setAttribute("id", "105")
p.setAttribute("state", "TX")
name = doc.createElement("name")
name.appendChild(doc.createTextNode("Emily Davis"))
p.appendChild(name)
doc.documentElement.appendChild(p)
print(len(doc.getElementsByTagName("patient")), p.toxml())
```

Output:

```text
4 <patient id="105" state="TX"><name>Emily Davis</name></patient>
```

### XML-I06 · Namespaces

Parse an HL7 CDA-like XML with a default namespace (`urn:hl7-org:v3`) and find elements using a namespace map `{"hl7": ...}`.

```python
import xml.etree.ElementTree as ET
text = """<ClinicalDocument xmlns="urn:hl7-org:v3"><recordTarget><patientRole><id extension="101"/>
          <patient><name><given>Maria</given><family>Lopez</family></name></patient></patientRole></recordTarget>
          </ClinicalDocument>"""
ns = {"hl7": "urn:hl7-org:v3"}
root = ET.fromstring(text)
print(root.tag)
print(root.find(".//hl7:id", ns).get("extension"), root.findtext(".//hl7:given", namespaces=ns),
      root.findtext(".//hl7:family", namespaces=ns))
```

Output:

```text
{urn:hl7-org:v3}ClinicalDocument
101 Maria Lopez
```

### XML-I07 · Generating with namespaces

Create XML in a namespace using `ET.register_namespace("amr", "https://amerimed.example/ns")` and Clark notation `{uri}tag`. Print it.

```python
import xml.etree.ElementTree as ET
uri = "https://amerimed.example/ns"
ET.register_namespace("amr", uri)
root = ET.Element(f"{{{uri}}}census", date="2024-03-01")
ET.SubElement(root, f"{{{uri}}}ward", name="ICU", count="5")
print(ET.tostring(root, encoding="unicode"))
```

Output:

```text
<amr:census xmlns:amr="https://amerimed.example/ns" date="2024-03-01"><amr:ward name="ICU" count="5" /></amr:census>
```

### XML-I08 · Mixed content and tail

Explain `.text` and `.tail`: parse `<note>BP <b>high</b> today, recheck <b>tomorrow</b>.</note>` and rebuild the plain text with
`itertext()` and by hand using text/tail.

```python
import xml.etree.ElementTree as ET
note = ET.fromstring("<note>BP <b>high</b> today, recheck <b>tomorrow</b>.</note>")
manual = (note.text or "") + "".join((b.text or "") + (b.tail or "") for b in note)
print("".join(note.itertext()), "|", manual, "|", repr(note[0].tail))
```

Output:

```text
BP high today, recheck tomorrow. | BP high today, recheck tomorrow. | ' today, recheck '
```

### XML-I09 · Escaping

Write a note containing `<`, `&` and quotes as element text and attribute value; show ElementTree escapes them automatically and reading
gives back the original text.

```python
import xml.etree.ElementTree as ET
note = 'BP < 120 & HR "normal"'
el = ET.Element("note", summary=note)
el.text = note
s = ET.tostring(el, encoding="unicode")
back = ET.fromstring(s)
print(s)
print(back.text == note, back.get("summary") == note)
```

Output:

```text
<note summary="BP &lt; 120 &amp; HR &quot;normal&quot;">BP &lt; 120 &amp; HR "normal"</note>
True True
```

### XML-I10 · Aggregation

From a claims XML (write it from CLAIMS) compute totals billed/paid per payer using XPath and a dict.

```python
import xml.etree.ElementTree as ET
from amerimed import CLAIMS
root = ET.Element("claims")
for c in CLAIMS:
    ET.SubElement(root, "claim", payer=c["payer"], billed=str(c["billed"]), paid=str(c["paid"]))
totals = {}
for c in ET.fromstring(ET.tostring(root)).iter("claim"):
    t = totals.setdefault(c.get("payer"), [0.0, 0.0])
    t[0] += float(c.get("billed"))
    t[1] += float(c.get("paid"))
print(totals)
```

Output:

```text
{'Medicare': [2600.0, 2080.0], 'Aetna': [6530.0, 4980.0], 'Cigna': [1250.5, 0.0], 'Medicaid': [8900.0, 0.0]}
```

### XML-I11 · Sorting elements

Sort the `<patient>` elements of `patients.xml` by date of birth and write the sorted document.

```python
import xml.etree.ElementTree as ET
tree = ET.parse(_write_sample())
root = tree.getroot()
root[:] = sorted(root, key=lambda p: p.findtext("dob"))
print([p.findtext("dob") for p in root])
```

Output:

```text
['1959-11-02', '1975-01-30', '1984-03-12']
```

### XML-I12 · Parse errors

Catch `ET.ParseError` for malformed XML (`<patient><name>Maria</patient>`) and print the line/column position.

```python
import xml.etree.ElementTree as ET
try:
    ET.fromstring("<patient>\n<name>Maria</patient>")
except ET.ParseError as e:
    print("ParseError:", e.position, str(e))
```

Output:

```text
ParseError: (2, 13) mismatched tag: line 2, column 13
```

### XML-I13 · Incremental parsing

Parse a large XML file with `ET.iterparse`, handling each `<patient>` on its `end` event and calling `elem.clear()` to free memory.
Generate 10,000 patients first and count those in TX.

```python
import xml.etree.ElementTree as ET
with open("big.xml", "w") as f:
    f.write("<patients>")
    for i in range(10_000):
        f.write(f'<patient id="{i}" state="{"TX" if i % 4 == 0 else "NY"}"><name>P{i}</name></patient>')
    f.write("</patients>")
tx = 0
for event, elem in ET.iterparse("big.xml", events=("end",)):
    if elem.tag == "patient":
        tx += elem.get("state") == "TX"
        elem.clear()
print(tx)
```

Output:

```text
2500
```

### XML-I14 · XML to JSON

Convert `patients.xml` to JSON with numbers and empty elements handled (`id` as int, `<email/>` as null).

```python
import json
import xml.etree.ElementTree as ET
root = ET.parse(_write_sample()).getroot()
out = [{"id": int(p.get("id")), "state": p.get("state"), **{c.tag: c.text for c in p}} for p in root]
print(json.dumps(out))
```

Output:

```text
[{"id": 101, "state": "TX", "name": "Maria Lopez", "dob": "1984-03-12", "insurance": "Medicare"}, {"id": 102, "state": "NY", "name": "James Carter", "dob": "1959-11-02", "insurance": "Aetna"}, {"id": 104, "state": "CA", "name": "Robert Chen", "dob": "1975-01-30", "insurance": "Medicaid", "email": null}]
```

### XML-I15 · Positional XPath

Use positional predicates in ElementTree XPath: the first patient (`patient[1]`), the last (`patient[last()]`), and patients that have
an `<email>` child (`patient[email]`).

```python
import xml.etree.ElementTree as ET
root = ET.parse(_write_sample()).getroot()
print(root.find("patient[1]").get("id"), root.find("patient[last()]").get("id"),
      [p.get("id") for p in root.findall("patient[email]")])
```

Output:

```text
101 104 ['104']
```

## Advanced

### XML-A01 · Streaming write with SAX

Write a large XML document with `xml.sax.saxutils.XMLGenerator` (event-based writing: startElement/characters/endElement), which escapes
text for you and never builds a tree. Export all ENCOUNTERS with a note containing `<` and `&`, then parse it back to verify.

```python
import xml.etree.ElementTree as ET
from xml.sax.saxutils import XMLGenerator
from amerimed import ENCOUNTERS
with open("encounters.xml", "w", encoding="utf-8") as f:
    gen = XMLGenerator(f, encoding="utf-8")
    gen.startDocument()
    gen.startElement("encounters", {})
    for e in ENCOUNTERS:
        gen.startElement("encounter", {"id": str(e["encounter_id"]), "type": e["type"]})
        gen.characters(f"charge < 1000 & ok" if (e["charge"] or 0) < 1000 else "charge >= 1000")
        gen.endElement("encounter")
    gen.endElement("encounters")
    gen.endDocument()
root = ET.parse("encounters.xml").getroot()
print(len(root), root[0].text, root[0].attrib)
```

Output:

```text
10 charge < 1000 & ok {'id': '1001', 'type': 'Outpatient'}
```

### XML-A02 · Generic converter

Write `to_xml(tag, obj)` that recursively converts dicts, lists and scalars to Elements (a list becomes a wrapper element with repeated
`<item>` children, None becomes an empty element with `nil="true"`), and `from_xml` for the reverse. Round-trip a nested patient
document.

```python
import xml.etree.ElementTree as ET

def to_xml(tag, obj):
    el = ET.Element(tag)
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, list):
                wrapper = ET.SubElement(el, k)
                wrapper.set("type", "list")
                for item in v:
                    wrapper.append(to_xml("item", item))
            else:
                el.append(to_xml(k, v))
    elif obj is None:
        el.set("nil", "true")
    else:
        el.text = str(obj)
    return el

def from_xml(el):
    if el.get("nil") == "true":
        return None
    if el.get("type") == "list":
        return [from_xml(c) for c in el]
    children = list(el)
    if not children:
        return el.text
    return {c.tag: from_xml(c) for c in children}

doc = {"id": "101", "name": "Maria Lopez", "email": None, "allergies": ["Latex", "Penicillin"],
       "address": {"city": "Austin", "zip": "78701"}}
el = to_xml("patient", doc)
print(ET.tostring(el, encoding="unicode"))
print(from_xml(el) == doc)
```

Output:

```text
<patient><id>101</id><name>Maria Lopez</name><email nil="true" /><allergies type="list"><item>Latex</item><item>Penicillin</item></allergies><address><city>Austin</city><zip>78701</zip></address></patient>
True
```

### XML-A03 · Security: XXE

Untrusted XML can contain entity expansion attacks ("billion laughs") or external entities. Show that the standard library's expat raises
for a nested-entity bomb only after work; explain in comments why `defusedxml` should be used for untrusted input, and implement a cheap
pre-check rejecting any DOCTYPE/ENTITY declarations.

```python
import xml.etree.ElementTree as ET
bomb = ('<?xml version="1.0"?><!DOCTYPE lolz [<!ENTITY lol "lol"><!ENTITY lol2 "&lol;&lol;&lol;&lol;">]>'
        "<lolz>&lol2;</lolz>")

def safe_fromstring(text):
    head = text[:2000].upper()
    if "<!DOCTYPE" in head or "<!ENTITY" in head:
        raise ValueError("DOCTYPE/ENTITY declarations are not allowed")
    return ET.fromstring(text)

try:
    safe_fromstring(bomb)
except ValueError as e:
    print("rejected:", e)
print(safe_fromstring("<patient id='101'/>").get("id"))
```

Output:

```text
rejected: DOCTYPE/ENTITY declarations are not allowed
101
```

### XML-A04 · HL7 CDA extraction

Extract a medication list from a CDA-like document with namespaces: each `<substanceAdministration>` has a `<manufacturedMaterial><code
displayName=...>` and a `<doseQuantity value= unit=>`. Return `[(drug, dose, unit)]`.

```python
import xml.etree.ElementTree as ET
cda = """<ClinicalDocument xmlns="urn:hl7-org:v3"><component><section>
  <entry><substanceAdministration><doseQuantity value="500" unit="mg"/><consumable><manufacturedProduct>
    <manufacturedMaterial><code code="6809" displayName="Metformin"/></manufacturedMaterial></manufacturedProduct></consumable>
  </substanceAdministration></entry>
  <entry><substanceAdministration><doseQuantity value="10" unit="mg"/><consumable><manufacturedProduct>
    <manufacturedMaterial><code code="29046" displayName="Lisinopril"/></manufacturedMaterial></manufacturedProduct></consumable>
  </substanceAdministration></entry></section></component></ClinicalDocument>"""
ns = {"h": "urn:hl7-org:v3"}
root = ET.fromstring(cda)
meds = [(sa.find(".//h:manufacturedMaterial/h:code", ns).get("displayName"),
         float(sa.find("h:doseQuantity", ns).get("value")), sa.find("h:doseQuantity", ns).get("unit"))
        for sa in root.iterfind(".//h:substanceAdministration", ns)]
print(meds)
```

Output:

```text
[('Metformin', 500.0, 'mg'), ('Lisinopril', 10.0, 'mg')]
```

### XML-A05 · Streaming write

Write a very large XML export (50,000 encounters) without building the whole tree in memory: write the opening tag, then serialise each
element with `ET.tostring` and write it, then the closing tag. Verify by counting with iterparse.

```python
import xml.etree.ElementTree as ET
with open("export.xml", "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<encounters>\n')
    for i in range(50_000):
        el = ET.Element("encounter", id=str(i), type="Outpatient" if i % 3 else "Emergency")
        f.write(ET.tostring(el, encoding="unicode") + "\n")
    f.write("</encounters>\n")
count = 0
for _, elem in ET.iterparse("export.xml"):
    if elem.tag == "encounter":
        count += 1
        elem.clear()
print(count)
```

Output:

```text
50000
```

### XML-A06 · SAX state machine

Use SAX to parse a claims XML with nested `<claim><lines><line code= amount=/>...</lines></claim>` and compute the total per claim while
validating that the declared `total` attribute matches the sum of lines.

```python
import xml.sax
xml_text = """<claims>
  <claim id="C-5001" total="180.00"><lines><line code="99213" amount="150.00"/><line code="36415" amount="30.00"/></lines></claim>
  <claim id="C-5002" total="5400.00"><lines><line code="99223" amount="5000.00"/><line code="80053" amount="350.00"/></lines></claim>
</claims>"""

class ClaimHandler(xml.sax.ContentHandler):
    def __init__(self):
        super().__init__()
        self.results = []

    def startElement(self, name, attrs):
        if name == "claim":
            self.claim, self.declared, self.sum = attrs["id"], float(attrs["total"]), 0.0
        elif name == "line":
            self.sum += float(attrs["amount"])

    def endElement(self, name):
        if name == "claim":
            self.results.append((self.claim, round(self.sum, 2), "ok" if abs(self.sum - self.declared) < 0.005 else "MISMATCH"))

h = ClaimHandler()
xml.sax.parseString(xml_text.encode(), h)
print(h.results)
```

Output:

```text
[('C-5001', 180.0, 'ok'), ('C-5002', 5350.0, 'MISMATCH')]
```

### XML-A07 · XML diff

Compare two versions of a patient XML element (attributes, child texts) and report additions, removals and changes with simple paths.

```python
import xml.etree.ElementTree as ET
old = ET.fromstring('<patient id="101" state="TX"><name>Maria Lopez</name><phone>512-555-0101</phone></patient>')
new = ET.fromstring('<patient id="101" state="CA"><name>Maria Lopez</name><email>m@x.com</email></patient>')

def flat(el):
    out = {f"@{k}": v for k, v in el.attrib.items()}
    out.update({c.tag: (c.text or "") for c in el})
    return out

a, b = flat(old), flat(new)
for key in sorted(a.keys() | b.keys()):
    if key not in b:
        print("removed", key, a[key])
    elif key not in a:
        print("added", key, b[key])
    elif a[key] != b[key]:
        print("changed", key, a[key], "->", b[key])
```

Output:

```text
changed @state TX -> CA
added email m@x.com
removed phone 512-555-0101
```

### XML-A08 · Templates and transformation

Transform `patients.xml` into an HTML table (an XSLT-like transformation done in Python with ElementTree), escaping text properly, and
write `patients.html`.

```python
import xml.etree.ElementTree as ET
root = ET.parse(_write_sample()).getroot()
html = ET.Element("table")
head = ET.SubElement(html, "tr")
for h in ("ID", "Name", "DOB", "Insurance"):
    ET.SubElement(head, "th").text = h
for p in root:
    row = ET.SubElement(html, "tr")
    for value in (p.get("id"), p.findtext("name"), p.findtext("dob"), p.findtext("insurance")):
        ET.SubElement(row, "td").text = value
ET.indent(html)
text = ET.tostring(html, encoding="unicode", method="html")
open("patients.html", "w").write(text)
print(text.splitlines()[:6])
```

Output:

```text
['<table>', '  <tr>', '    <th>ID</th>', '    <th>Name</th>', '    <th>DOB</th>', '    <th>Insurance</th>']
```

### XML-A09 · Merging documents

Merge two patient XML files from different sites, de-duplicating by `id` (the second file wins for conflicting child values), and write a
merged document sorted by id.

```python
import xml.etree.ElementTree as ET
site_a = ET.fromstring('<patients><patient id="101"><name>Maria Lopez</name><phone>1</phone></patient>'
                       '<patient id="102"><name>James Carter</name></patient></patients>')
site_b = ET.fromstring('<patients><patient id="101"><phone>2</phone><email>m@x.com</email></patient>'
                       '<patient id="103"><name>Aisha Khan</name></patient></patients>')
merged = {}
for doc in (site_a, site_b):
    for p in doc:
        target = merged.setdefault(p.get("id"), {})
        target.update({c.tag: c.text for c in p})
root = ET.Element("patients")
for pid in sorted(merged):
    el = ET.SubElement(root, "patient", id=pid)
    for tag, text in merged[pid].items():
        ET.SubElement(el, tag).text = text
print(ET.tostring(root, encoding="unicode"))
```

Output:

```text
<patients><patient id="101"><name>Maria Lopez</name><phone>2</phone><email>m@x.com</email></patient><patient id="102"><name>James Carter</name></patient><patient id="103"><name>Aisha Khan</name></patient></patients>
```

### XML-A10 · DOM vs SAX vs iterparse

Benchmark parsing a 20,000-patient XML with minidom (DOM), SAX and `ET.iterparse` by counting patients. Print whether iterparse/SAX beat
minidom (they should) and whether all counts match.

```python
import time
import xml.etree.ElementTree as ET
import xml.sax
from xml.dom import minidom
with open("big.xml", "w") as f:
    f.write("<patients>" + "".join(f'<patient id="{i}"><name>P{i}</name></patient>' for i in range(20_000)) + "</patients>")
t = {}
start = time.perf_counter()
n_dom = len(minidom.parse("big.xml").getElementsByTagName("patient"))
t["dom"] = time.perf_counter() - start

class H(xml.sax.ContentHandler):
    n = 0

    def startElement(self, name, attrs):
        if name == "patient":
            H.n += 1

start = time.perf_counter()
xml.sax.parse("big.xml", H())
t["sax"] = time.perf_counter() - start
start = time.perf_counter()
n_iter = 0
for _, el in ET.iterparse("big.xml"):
    if el.tag == "patient":
        n_iter += 1
        el.clear()
t["iterparse"] = time.perf_counter() - start
print(n_dom == H.n == n_iter, "streaming faster than DOM:", min(t["sax"], t["iterparse"]) < t["dom"])
```

Output:

```text
True streaming faster than DOM: True
```

### XML-A11 · Validation without schema

Write structural checks in Python for `patients.xml`: every patient has a unique numeric `id`, a non-empty `<name>`, a valid ISO
`<dob>`, and no unknown child tags. Report problems with element paths (use index-based paths like `patient[3]/dob`).

```python
import xml.etree.ElementTree as ET
from datetime import date
text = ('<patients><patient id="101"><name>Maria</name><dob>1984-03-12</dob></patient>'
        '<patient id="101"><name/><dob>1984-02-30</dob><ssn>x</ssn></patient><patient id="x"><dob>2000-01-01</dob></patient></patients>')
allowed = {"name", "dob", "insurance", "email"}
seen, problems = set(), []
for i, p in enumerate(ET.fromstring(text), 1):
    path = f"patient[{i}]"
    pid = p.get("id", "")
    if not pid.isdigit():
        problems.append(f"{path}/@id not numeric")
    elif pid in seen:
        problems.append(f"{path}/@id duplicate {pid}")
    seen.add(pid)
    if not (p.findtext("name") or "").strip():
        problems.append(f"{path}/name missing or empty")
    try:
        date.fromisoformat(p.findtext("dob") or "")
    except ValueError:
        problems.append(f"{path}/dob invalid")
    problems += [f"{path}/{c.tag} unknown element" for c in p if c.tag not in allowed]
print(problems)
```

Output:

```text
['patient[2]/@id duplicate 101', 'patient[2]/name missing or empty', 'patient[2]/dob invalid', 'patient[2]/ssn unknown element', 'patient[3]/@id not numeric', 'patient[3]/name missing or empty']
```

### XML-A12 · Canonical form and signing

Produce a canonical XML string with `ET.canonicalize` so semantically equal documents (attribute order, whitespace) compare equal; hash
it with SHA-256 for tamper detection.

```python
import hashlib
import xml.etree.ElementTree as ET
a = '<claim  status="Paid" id="C-5001"><paid>144.00</paid></claim>'
b = '<claim id="C-5001" status="Paid"><paid>144.00</paid></claim>'
ca, cb = ET.canonicalize(a), ET.canonicalize(b)
print(ca == cb, a == b, hashlib.sha256(ca.encode()).hexdigest()[:16])
```

Output:

```text
True False 0c7df5a519f58246
```

### XML-A13 · SOAP-style envelope

Build a SOAP-like request envelope with namespaces for an eligibility check (`<soap:Envelope><soap:Body><elig:CheckEligibility>`) and
parse a fake SOAP response to extract `<elig:Eligible>` and `<elig:Copay>`.

```python
import xml.etree.ElementTree as ET
SOAP, ELIG = "http://schemas.xmlsoap.org/soap/envelope/", "https://amerimed.example/eligibility"
ET.register_namespace("soap", SOAP)
ET.register_namespace("elig", ELIG)
env = ET.Element(f"{{{SOAP}}}Envelope")
req = ET.SubElement(ET.SubElement(env, f"{{{SOAP}}}Body"), f"{{{ELIG}}}CheckEligibility")
ET.SubElement(req, f"{{{ELIG}}}MemberId").text = "AET-102"
print(ET.tostring(env, encoding="unicode"))
response = (f'<soap:Envelope xmlns:soap="{SOAP}" xmlns:elig="{ELIG}"><soap:Body><elig:Result>'
            "<elig:Eligible>true</elig:Eligible><elig:Copay>25.00</elig:Copay></elig:Result></soap:Body></soap:Envelope>")
ns = {"soap": SOAP, "elig": ELIG}
r = ET.fromstring(response)
print(r.findtext(".//elig:Eligible", namespaces=ns) == "true", float(r.findtext(".//elig:Copay", namespaces=ns)))
```

Output:

```text
<soap:Envelope xmlns:elig="https://amerimed.example/eligibility" xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"><soap:Body><elig:CheckEligibility><elig:MemberId>AET-102</elig:MemberId></elig:CheckEligibility></soap:Body></soap:Envelope>
True 25.0
```

### XML-A14 · Round-trip fidelity

Show what ElementTree loses on a round trip (comments, processing instructions, the XML declaration's standalone, attribute quote style)
and use `ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))` to keep comments.

```python
import xml.etree.ElementTree as ET
text = "<?xml version='1.0'?><!-- export v2 --><census><!-- ICU first --><ward name='ICU'/></census>"
plain = ET.tostring(ET.fromstring(text), encoding="unicode")
parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
kept = ET.tostring(ET.fromstring(text, parser=parser), encoding="unicode")
print(plain)
print(kept)
```

Output:

```text
<census><ward name="ICU" /></census>
<census><!-- ICU first --><ward name="ICU" /></census>
```

### XML-A15 · Converting CSV to XML

Convert the claims CSV (written from CLAIMS) into XML grouped by payer (`<payer name="..."><claim .../></payer>`), with a `count` and
`total` attribute on each payer computed during conversion.

```python
import csv
import xml.etree.ElementTree as ET
from amerimed import CLAIMS
with open("claims.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(CLAIMS[0]))
    w.writeheader()
    w.writerows(CLAIMS)
root, payers = ET.Element("claims"), {}
with open("claims.csv", newline="") as f:
    for row in csv.DictReader(f):
        el = payers.get(row["payer"])
        if el is None:
            el = payers[row["payer"]] = ET.SubElement(root, "payer", name=row["payer"], count="0", total="0.00")
        ET.SubElement(el, "claim", id=row["claim_id"], billed=row["billed"], status=row["status"])
        el.set("count", str(int(el.get("count")) + 1))
        el.set("total", f"{float(el.get('total')) + float(row['billed']):.2f}")
print([(p.get("name"), p.get("count"), p.get("total")) for p in root])
```

Output:

```text
[('Medicare', '3', '2600.00'), ('Aetna', '3', '6530.00'), ('Cigna', '1', '1250.50'), ('Medicaid', '1', '8900.00')]
```

## Expert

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

```python
import xml.etree.ElementTree as ET

    DOC = '''<ClinicalDocument xmlns="urn:hl7-org:v3" xmlns:am="https://amerimed.example/ext">
  <patient><name><given>Aisha</given><family>Khan</family></name></patient>
  <component>
    <observation code="8867-4" interpretation="H"><value unit="bpm">104</value></observation>
    <observation code="8310-5" interpretation="H"><value unit="degF">101.3</value></observation>
    <observation code="8480-6"><value unit="mmHg">118</value><am:note>seated</am:note></observation>
  </component>
</ClinicalDocument>'''

    NS = {"v3": "urn:hl7-org:v3", "am": "https://amerimed.example/ext"}

    def read_cda(text):
        root = ET.fromstring(text)
        name = root.find("v3:patient/v3:name", NS)
        obs = [(o.get("code"), float(o.find("v3:value", NS).text), o.find("v3:value", NS).get("unit"))
               for o in root.iterfind(".//v3:observation", NS)]
        high = [o.get("code") for o in root.iterfind(".//v3:observation[@interpretation='H']", NS)]
        notes = [n.text for n in root.iterfind(".//am:note", NS)]
        full = f"{name.findtext('v3:given', namespaces=NS)} {name.findtext('v3:family', namespaces=NS)}"
        return {"name": full, "obs": obs, "high": high, "notes": notes}

    r = read_cda(DOC)
    print(r)
    assert r["name"] == "Aisha Khan"
    assert r["obs"] == [("8867-4", 104.0, "bpm"), ("8310-5", 101.3, "degF"), ("8480-6", 118.0, "mmHg")]
    assert r["high"] == ["8867-4", "8310-5"] and r["notes"] == ["seated"]
    assert ET.fromstring(DOC).find("patient") is None
```

Output:

```text
{'name': 'Aisha Khan', 'obs': [('8867-4', 104.0, 'bpm'), ('8310-5', 101.3, 'degF'), ('8480-6', 118.0, 'mmHg')], 'high': ['8867-4', '8310-5'], 'notes': ['seated']}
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

```python
import xml.sax
import xml.etree.ElementTree as ET

PAYERS = ["Medicare", "Aetna", "Cigna"]

def make_feed(path, n):
    with open(path, "w", encoding="utf-8") as f:
        f.write("<claims>\n")
        for i in range(n):
            paid = "" if i % 1000 == 0 else f"<paid>{i % 100}</paid>"
            f.write(f'<claim id="C-{i}"><payer>{PAYERS[i % 3]}</payer>{paid}</claim>\n')
        f.write("</claims>\n")

class ClaimHandler(xml.sax.ContentHandler):
    def __init__(self):
        super().__init__()
        self.totals, self.missing = {}, 0
        self.text, self.payer, self.paid = [], None, None

    def startElement(self, name, attrs):
        self.text = []
        if name == "claim":
            self.payer, self.paid = None, None

    def characters(self, content):
        self.text.append(content)  # may be called several times for one text node

    def endElement(self, name):
        value = "".join(self.text).strip()
        if name == "payer":
            self.payer = value
        elif name == "paid":
            self.paid = float(value)
        elif name == "claim":
            t = self.totals.setdefault(self.payer, {"claims": 0, "paid": 0.0})
            t["claims"] += 1
            if self.paid is None:
                self.missing += 1
            else:
                t["paid"] += self.paid

def with_sax(path):
    h = ClaimHandler()
    xml.sax.parse(path, h)
    return {**h.totals, "missing_paid": h.missing}

def with_iterparse(path):
    totals, missing = {}, 0
    for event, elem in ET.iterparse(path, events=("end",)):
        if elem.tag == "claim":
            payer, paid = elem.findtext("payer"), elem.findtext("paid")
            t = totals.setdefault(payer, {"claims": 0, "paid": 0.0})
            t["claims"] += 1
            if paid is None:
                missing += 1
            else:
                t["paid"] += float(paid)
            elem.clear()  # free the finished element
    return {**totals, "missing_paid": missing}

make_feed("feed.xml", 50_000)
a, b = with_sax("feed.xml"), with_iterparse("feed.xml")
print(a)
assert a == b
assert a["Medicare"] == {"claims": 16667, "paid": 825033.0} and a["missing_paid"] == 50
```

Output:

```text
{'Medicare': {'claims': 16667, 'paid': 825033.0}, 'Aetna': {'claims': 16667, 'paid': 825000.0}, 'Cigna': {'claims': 16666, 'paid': 824967.0}, 'missing_paid': 50}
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

```python
import xml.etree.ElementTree as ET
from amerimed import ENCOUNTERS

TYPES = {"int": int, "float": float, "str": str, "bool": lambda s: s == "True"}

def to_xml(table_name, rows):
    root = ET.Element(table_name)
    for row in rows:
        r = ET.SubElement(root, "row")
        for k, v in row.items():
            el = ET.SubElement(r, k)
            if v is None:
                el.set("nil", "true")
            else:
                el.set("type", type(v).__name__)
                el.text = str(v)
    ET.indent(root)
    return ET.tostring(root, encoding="unicode")

def from_xml(text):
    rows = []
    for r in ET.fromstring(text):
        row = {}
        for el in r:
            row[el.tag] = None if el.get("nil") == "true" else TYPES[el.get("type")](el.text or "")
        rows.append(row)
    return rows

text = to_xml("encounters", ENCOUNTERS)
print("\n".join(text.splitlines()[:10]))
assert '<charge nil="true" />' in text and '<charge type="float">180.0</charge>' in text
assert from_xml(text) == ENCOUNTERS
tricky = [{"note": 'BP < 120 & "stable"', "n": 3}]
assert from_xml(to_xml("notes", tricky)) == tricky and "&lt; 120 &amp;" in to_xml("notes", tricky)
```

Output:

```text
<encounters>
  <row>
    <encounter_id type="int">1001</encounter_id>
    <patient_id type="int">101</patient_id>
    <provider_id type="int">2</provider_id>
    <date type="str">2024-01-05</date>
    <type type="str">Outpatient</type>
    <status type="str">Closed</status>
    <charge type="float">180.0</charge>
  </row>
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

```python
from xml.dom import minidom

    PLAN = '''<carePlan patient="101">
  <task id="t1" status="done">HbA1c test</task>
  <task id="t2" status="open">Diet consult</task>
  <task id="t3" status="cancelled">Eye exam</task>
</carePlan>'''

    def strip_whitespace(node):
        for child in list(node.childNodes):
            if child.nodeType == child.TEXT_NODE and not child.data.strip():
                node.removeChild(child)
            else:
                strip_whitespace(child)

    def edit_plan(text):
        doc = minidom.parseString(text)
        strip_whitespace(doc)
        plan = doc.documentElement
        for task in plan.getElementsByTagName("task"):
            if task.getAttribute("id") == "t2":
                task.setAttribute("status", "done")
        for task in list(plan.getElementsByTagName("task")):
            if task.getAttribute("status") == "cancelled":
                plan.removeChild(task).unlink()
        new = doc.createElement("task")
        new.setAttribute("id", "t4")
        new.setAttribute("status", "open")
        new.appendChild(doc.createTextNode("Foot exam"))
        plan.appendChild(new)
        plan.insertBefore(doc.createComment(" edited by nurse ann "), plan.firstChild)
        return doc.toprettyxml(indent="  ")

    out = edit_plan(PLAN)
    print(out)
    lines = [l for l in out.splitlines() if l.strip()]
    assert lines[1] == '<carePlan patient="101">'
    assert '<task id="t2" status="done">Diet consult</task>' in out and "t3" not in out
    assert '<task id="t4" status="open">Foot exam</task>' in out and "<!-- edited by nurse ann -->" in out
    assert all(l.strip() for l in out.splitlines()[:-1])
```

Output:

```text
<?xml version="1.0" ?>
<carePlan patient="101">
  <!-- edited by nurse ann -->
  <task id="t1" status="done">HbA1c test</task>
  <task id="t2" status="done">Diet consult</task>
  <task id="t4" status="open">Foot exam</task>
</carePlan>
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

```python
import re
import xml.etree.ElementTree as ET

def make_bomb(levels=3, factor=10):
    ents = ['<!ENTITY lol0 "lol">']
    for i in range(1, levels + 1):
        ents.append(f'<!ENTITY lol{i} "{f"&lol{i - 1};" * factor}">')
    return f'<?xml version="1.0"?><!DOCTYPE bomb [{"".join(ents)}]><bomb>&lol{levels};</bomb>'

def safe_parse(text):
    # In production use defusedxml.ElementTree.fromstring, which blocks these and other XML attacks.
    if re.search(r"<!\s*(DOCTYPE|ENTITY)", text, re.IGNORECASE):
        raise ValueError("DTDs and entity declarations are not allowed")
    return ET.fromstring(text)

bomb = make_bomb(levels=3, factor=10)
expanded = ET.fromstring(bomb).text
print(f"{len(bomb)} bytes of XML expanded to {len(expanded)} characters")
assert len(expanded) == 1000 * len("lol")
try:
    safe_parse(bomb)
    raise AssertionError
except ValueError as e:
    print("ValueError:", e)
assert safe_parse("<patient id='101'/>").get("id") == "101"
```

Output:

```text
309 bytes of XML expanded to 3000 characters
ValueError: DTDs and entity declarations are not allowed
```
