import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("XSD", "36 · XML Schema Validation (xmlschema)", "python-libraries/xmlschema",
          "Subtopics: writing XSD schemas (elements, attributes, simple and complex types, restrictions, occurrence), "
          "validating with `xmlschema.XMLSchema`, `is_valid`, `iter_errors`, decoding XML to dicts (`to_dict`) and "
          "encoding dicts back to XML.", requires=["xmlschema"])

PATIENT_XSD = """<?xml version="1.0" encoding="UTF-8"?>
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
</xs:schema>"""

GOOD_XML = """<patients>
  <patient id="101" state="TX"><name>Maria Lopez</name><dob>1984-03-12</dob><insurance>Medicare</insurance></patient>
  <patient id="102" state="NY"><name>James Carter</name><dob>1959-11-02</dob><insurance>Aetna</insurance></patient>
</patients>"""


def _files(xml_text=GOOD_XML):
    """Write patient.xsd and patients.xml (helper used by the answers)."""
    with open("patient.xsd", "w", encoding="utf-8") as f:
        f.write(PATIENT_XSD)
    with open("patients.xml", "w", encoding="utf-8") as f:
        f.write(xml_text)
    return "patient.xsd", "patients.xml"


T.intro += ("\n\nMost questions use this schema as `patient.xsd`:\n\n```xml\n" + PATIENT_XSD +
            "\n```\n\nand this valid document as `patients.xml`:\n\n```xml\n" + GOOD_XML + "\n```")

# ---------------- Beginner ----------------
@T.q(B, "Load a schema", """
Load `patient.xsd` with `xmlschema.XMLSchema` and print the names of its global elements and types.""")
def _():
    import xmlschema
    xsd, _ = _files()
    schema = xmlschema.XMLSchema(xsd)
    print(list(schema.elements), [t for t in schema.types])

@T.q(B, "is_valid", """
Check whether `patients.xml` is valid with `schema.is_valid(...)`.""")
def _():
    import xmlschema
    xsd, xml = _files()
    print(xmlschema.XMLSchema(xsd).is_valid(xml))

@T.q(B, "validate", """
Validate a document where a patient has an invalid date `1984-02-30` using `schema.validate`, catching `xmlschema.XMLSchemaValidationError`.
Print the error's `reason`.""")
def _():
    import xmlschema
    xsd, xml = _files(GOOD_XML.replace("1984-03-12", "1984-02-30"))
    try:
        xmlschema.XMLSchema(xsd).validate(xml)
    except xmlschema.XMLSchemaValidationError as e:
        print(e.reason)

@T.q(B, "Missing required attribute", """
Remove the `state` attribute from the first patient and show the validation error.""")
def _():
    import xmlschema
    xsd, xml = _files(GOOD_XML.replace(' state="TX"', "", 1))
    try:
        xmlschema.XMLSchema(xsd).validate(xml)
    except xmlschema.XMLSchemaValidationError as e:
        print(e.reason)

@T.q(B, "Pattern restriction", """
Use a lower-case state `tx`; the `StateCode` pattern `[A-Z]{2}` should reject it. Print `is_valid`.""")
def _():
    import xmlschema
    xsd, xml = _files(GOOD_XML.replace('state="TX"', 'state="tx"'))
    print(xmlschema.XMLSchema(xsd).is_valid(xml))

@T.q(B, "Element order", """
`xs:sequence` enforces order. Put `<dob>` before `<name>` in a patient and check validity.""")
def _():
    import xmlschema
    bad = GOOD_XML.replace("<name>Maria Lopez</name><dob>1984-03-12</dob>", "<dob>1984-03-12</dob><name>Maria Lopez</name>")
    xsd, xml = _files(bad)
    print(xmlschema.XMLSchema(xsd).is_valid(xml))

@T.q(B, "Optional elements", """
Add an `<email>` to one patient (allowed: `minOccurs="0"`) and confirm the document is still valid.""")
def _():
    import xmlschema
    xsd, xml = _files(GOOD_XML.replace("<insurance>Aetna</insurance>", "<insurance>Aetna</insurance><email>j@x.com</email>"))
    print(xmlschema.XMLSchema(xsd).is_valid(xml))

@T.q(B, "Validate from string", """
Validate an XML string directly (not a file) with `schema.is_valid(xml_string)`.""")
def _():
    import xmlschema
    xsd, _ = _files()
    print(xmlschema.XMLSchema(xsd).is_valid(GOOD_XML))

@T.q(B, "to_dict", """
Decode `patients.xml` to Python data with `schema.to_dict(...)` and print the first patient's name and dob (note the types).""")
def _():
    import xmlschema
    xsd, xml = _files()
    data = xmlschema.XMLSchema(xsd).to_dict(xml)
    p = data["patient"][0]
    print(p["name"], p["dob"], p["@id"], type(p["@id"]).__name__)

@T.q(B, "Attribute types", """
Use `id="abc"` (not a positive integer) and print the error reason.""")
def _():
    import xmlschema
    xsd, xml = _files(GOOD_XML.replace('id="101"', 'id="abc"'))
    try:
        xmlschema.XMLSchema(xsd).validate(xml)
    except xmlschema.XMLSchemaValidationError as e:
        print(e.reason)

@T.q(B, "Unknown elements", """
Add an unexpected `<ssn>` element to a patient and check validity.""")
def _():
    import xmlschema
    xsd, xml = _files(GOOD_XML.replace("<insurance>Medicare</insurance>", "<insurance>Medicare</insurance><ssn>x</ssn>"))
    print(xmlschema.XMLSchema(xsd).is_valid(xml))

@T.q(B, "Schema from string", """
Build a tiny schema inline from a string (an element `claim` of type `xs:decimal`) and validate `<claim>144.00</claim>` and
`<claim>abc</claim>`.""")
def _():
    import xmlschema
    schema = xmlschema.XMLSchema("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
        <xs:element name="claim" type="xs:decimal"/></xs:schema>""")
    print(schema.is_valid("<claim>144.00</claim>"), schema.is_valid("<claim>abc</claim>"))

@T.q(B, "Built-in types", """
Write a schema with elements of types `xs:integer`, `xs:boolean`, `xs:date` and `xs:decimal`, then decode a document and print the
Python types produced.""")
def _():
    import xmlschema
    schema = xmlschema.XMLSchema("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:element name="vital"><xs:complexType><xs:sequence>
        <xs:element name="hr" type="xs:integer"/><xs:element name="fasting" type="xs:boolean"/>
        <xs:element name="date" type="xs:date"/><xs:element name="temp" type="xs:decimal"/>
      </xs:sequence></xs:complexType></xs:element></xs:schema>""")
    d = schema.to_dict("<vital><hr>72</hr><fasting>true</fasting><date>2024-03-01</date><temp>98.6</temp></vital>")
    print({k: type(v).__name__ for k, v in d.items()})

@T.q(B, "Counting errors", """
Use `iter_errors` to count all errors in a document with two bad patients (bad date and bad state).""")
def _():
    import xmlschema
    bad = GOOD_XML.replace("1984-03-12", "1984-13-12").replace('state="NY"', 'state="New York"')
    xsd, xml = _files(bad)
    print(len(list(xmlschema.XMLSchema(xsd).iter_errors(xml))))

@T.q(B, "Root element", """
Validate a document whose root element is `<people>` instead of `<patients>` and print whether it is valid.""")
def _():
    import xmlschema
    xsd, xml = _files(GOOD_XML.replace("<patients>", "<people>").replace("</patients>", "</people>"))
    print(xmlschema.XMLSchema(xsd).is_valid(xml))

# ---------------- Intermediate ----------------
@T.q(I, "iter_errors details", """
For every validation error print the element path (`error.path`) and reason, for a document with three different problems.""")
def _():
    import xmlschema
    bad = (GOOD_XML.replace("1984-03-12", "03/12/1984").replace('id="102"', 'id="-2"')
           .replace("<insurance>Aetna</insurance>", "<insurance>Aetna</insurance><notes/>"))
    xsd, xml = _files(bad)
    for e in xmlschema.XMLSchema(xsd).iter_errors(xml):
        print(e.path, "-", e.reason)

@T.q(I, "Enumerations", """
Write a schema for `<claim>` with an attribute `status` restricted by `xs:enumeration` to Paid/Denied/Pending and validate each claim in
CLAIMS converted to XML.""")
def _():
    import xmlschema
    from amerimed import CLAIMS
    schema = xmlschema.XMLSchema("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:element name="claim"><xs:complexType>
        <xs:attribute name="id" type="xs:string" use="required"/>
        <xs:attribute name="status" use="required"><xs:simpleType><xs:restriction base="xs:string">
          <xs:enumeration value="Paid"/><xs:enumeration value="Denied"/><xs:enumeration value="Pending"/>
        </xs:restriction></xs:simpleType></xs:attribute>
      </xs:complexType></xs:element></xs:schema>""")
    docs = [f'<claim id="{c["claim_id"]}" status="{c["status"]}"/>' for c in CLAIMS] + ['<claim id="X" status="Lost"/>']
    print([schema.is_valid(d) for d in docs])

@T.q(I, "Numeric restrictions", """
Restrict systolic blood pressure with `minInclusive`/`maxInclusive` (70-250) and money with `fractionDigits=2`. Validate good and bad values.""")
def _():
    import xmlschema
    schema = xmlschema.XMLSchema("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:element name="reading"><xs:complexType><xs:sequence>
        <xs:element name="systolic"><xs:simpleType><xs:restriction base="xs:integer">
          <xs:minInclusive value="70"/><xs:maxInclusive value="250"/></xs:restriction></xs:simpleType></xs:element>
        <xs:element name="copay"><xs:simpleType><xs:restriction base="xs:decimal">
          <xs:fractionDigits value="2"/></xs:restriction></xs:simpleType></xs:element>
      </xs:sequence></xs:complexType></xs:element></xs:schema>""")
    for s, c in ((128, "25.00"), (300, "25.00"), (128, "25.001")):
        print(s, c, schema.is_valid(f"<reading><systolic>{s}</systolic><copay>{c}</copay></reading>"))

@T.q(I, "Occurrence constraints", """
Require that each `<encounter>` has between 1 and 3 `<diagnosis>` elements (`minOccurs`/`maxOccurs`). Validate encounters with 0, 2 and 4
diagnoses.""")
def _():
    import xmlschema
    schema = xmlschema.XMLSchema("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:element name="encounter"><xs:complexType><xs:sequence>
        <xs:element name="diagnosis" type="xs:string" minOccurs="1" maxOccurs="3"/>
      </xs:sequence></xs:complexType></xs:element></xs:schema>""")
    for n in (0, 2, 4):
        print(n, schema.is_valid("<encounter>" + "<diagnosis>I10</diagnosis>" * n + "</encounter>"))

@T.q(I, "Decoding to JSON", """
Decode `patients.xml` with `to_dict` and dump it as JSON (convert dates with `default=str`).""")
def _():
    import json
    import xmlschema
    xsd, xml = _files()
    print(json.dumps(xmlschema.XMLSchema(xsd).to_dict(xml), default=str)[:160])

@T.q(I, "Encoding to XML", """
Encode a Python dict back to XML with `schema.encode(data, path="patients")` (or `xmlschema.from_json`) and print the element as text.""")
def _():
    import xml.etree.ElementTree as ET
    import xmlschema
    xsd, _ = _files()
    schema = xmlschema.XMLSchema(xsd)
    data = {"patient": [{"@id": 105, "@state": "TX", "name": "Emily Davis", "dob": "2001-09-14", "insurance": "Aetna"}]}
    print(ET.tostring(schema.encode(data, path="patients"), encoding="unicode"))

@T.q(I, "Lazy validation", """
Validate a large generated document (5,000 patients) with `lazy=True` resources to keep memory low, and count errors (make every 1000th
patient invalid).""")
def _():
    import xmlschema
    rows = "".join(f'<patient id="{i}" state="{"TX" if i % 1000 else "texas"}"><name>P{i}</name><dob>2000-01-01</dob>'
                   f"<insurance>Aetna</insurance></patient>" for i in range(1, 5001))
    xsd, xml = _files(f"<patients>{rows}</patients>")
    schema = xmlschema.XMLSchema(xsd)
    resource = xmlschema.XMLResource(xml, lazy=True)
    print(len(list(schema.iter_errors(resource))))

@T.q(I, "Reusable complex types", """
Define a named complexType `AddressType` (street, city, zip with 5-digit pattern) and reuse it for both `home` and `billing` addresses in a
`<patient>`. Validate a document with a bad billing zip.""")
def _():
    import xmlschema
    schema = xmlschema.XMLSchema("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:complexType name="AddressType"><xs:sequence>
        <xs:element name="city" type="xs:string"/>
        <xs:element name="zip"><xs:simpleType><xs:restriction base="xs:string"><xs:pattern value="\\d{5}"/></xs:restriction>
        </xs:simpleType></xs:element></xs:sequence></xs:complexType>
      <xs:element name="patient"><xs:complexType><xs:sequence>
        <xs:element name="home" type="AddressType"/><xs:element name="billing" type="AddressType"/>
      </xs:sequence></xs:complexType></xs:element></xs:schema>""")
    doc = "<patient><home><city>Austin</city><zip>78701</zip></home><billing><city>Austin</city><zip>787</zip></billing></patient>"
    print([e.path for e in schema.iter_errors(doc)])

@T.q(I, "Choice", """
Use `xs:choice` so a payment has either `<card>` or `<insurance>` but not both. Validate three documents.""")
def _():
    import xmlschema
    schema = xmlschema.XMLSchema("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:element name="payment"><xs:complexType><xs:choice>
        <xs:element name="card" type="xs:string"/><xs:element name="insurance" type="xs:string"/>
      </xs:choice></xs:complexType></xs:element></xs:schema>""")
    for doc in ("<payment><card>4242</card></payment>", "<payment><insurance>Aetna</insurance></payment>",
                "<payment><card>4242</card><insurance>Aetna</insurance></payment>"):
        print(schema.is_valid(doc))

@T.q(I, "Default and fixed values", """
Give an attribute `currency` a `default="USD"` and an element `version` a `fixed="2"`. Decode a document without currency to see the default
filled in, and validate a wrong fixed value.""")
def _():
    import xmlschema
    schema = xmlschema.XMLSchema("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:element name="claim"><xs:complexType><xs:sequence>
        <xs:element name="version" type="xs:string" fixed="2"/></xs:sequence>
        <xs:attribute name="currency" type="xs:string" default="USD"/>
      </xs:complexType></xs:element></xs:schema>""")
    print(schema.to_dict("<claim><version>2</version></claim>"), schema.is_valid("<claim><version>3</version></claim>"))

@T.q(I, "Validation report", """
Produce a validation report for several files in a folder (some valid, some not), listing per file: valid or the first 2 errors.""")
def _():
    import os
    import xmlschema
    xsd, _ = _files()
    schema = xmlschema.XMLSchema(xsd)
    os.mkdir("inbox")
    docs = {"a.xml": GOOD_XML, "b.xml": GOOD_XML.replace("1984-03-12", "x"), "c.xml": GOOD_XML.replace('state="NY"', 'state="ny"')}
    for name, text in docs.items():
        open(f"inbox/{name}", "w").write(text)
    for name in sorted(os.listdir("inbox")):
        errs = list(schema.iter_errors(f"inbox/{name}"))
        print(name, "valid" if not errs else [e.reason[:50] for e in errs[:2]])

@T.q(I, "Generating XML then validating", """
Generate XML for all PATIENTS with ElementTree (patient id/state attributes, name/dob/insurance/email children; skip email when None) and
validate it against `patient.xsd`.""")
def _():
    import xml.etree.ElementTree as ET
    import xmlschema
    from amerimed import PATIENTS
    root = ET.Element("patients")
    for p in PATIENTS:
        el = ET.SubElement(root, "patient", id=str(p["patient_id"]), state=p["state"])
        for tag in ("name", "dob", "insurance", "email"):
            if p[tag] is not None:
                ET.SubElement(el, tag).text = p[tag]
    xsd, _ = _files()
    print(xmlschema.XMLSchema(xsd).is_valid(ET.tostring(root, encoding="unicode")))

@T.q(I, "Keys and uniqueness", """
Add an `xs:unique` constraint on `patient/@id` in the `patients` element and show that duplicate ids are rejected.""")
def _():
    import xmlschema
    xsd = PATIENT_XSD.replace("""    </xs:complexType>
  </xs:element>
</xs:schema>""", """    </xs:complexType>
    <xs:unique name="uniquePatientId"><xs:selector xpath="patient"/><xs:field xpath="@id"/></xs:unique>
  </xs:element>
</xs:schema>""")
    schema = xmlschema.XMLSchema(xsd)
    dup = GOOD_XML.replace('id="102"', 'id="101"')
    print(schema.is_valid(GOOD_XML), schema.is_valid(dup))

@T.q(I, "Namespaces", """
Write a schema with a `targetNamespace="https://amerimed.example/claims"` and validate a namespaced claim document; show that the same
document without the namespace is invalid.""")
def _():
    import xmlschema
    schema = xmlschema.XMLSchema("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"
        targetNamespace="https://amerimed.example/claims" elementFormDefault="qualified">
      <xs:element name="claim"><xs:complexType><xs:sequence><xs:element name="paid" type="xs:decimal"/></xs:sequence>
      </xs:complexType></xs:element></xs:schema>""")
    good = '<claim xmlns="https://amerimed.example/claims"><paid>144.00</paid></claim>'
    print(schema.is_valid(good), schema.is_valid("<claim><paid>144.00</paid></claim>"))

@T.q(I, "Schema introspection", """
Walk the schema components: for the `patient` element list its child element names, their types and `min_occurs`, plus its attributes.""")
def _():
    import xmlschema
    xsd, _ = _files()
    schema = xmlschema.XMLSchema(xsd)
    patient = schema.elements["patients"].type.content[0]
    print([(e.name, e.type.local_name or "anonymous", e.min_occurs) for e in patient.type.content])
    print(list(patient.type.attributes))

# ---------------- Advanced ----------------
@T.q(A, "Schema for claims batch", """
Write a full XSD for a claims batch: header (batch id, created dateTime, count), claims with id pattern `C-\\d{4}`, payer enumeration,
billed/paid decimals >= 0 with 2 fraction digits, and status enum. Generate XML from CLAIMS and validate; then break 3 things and list the
errors.""")
def _():
    import xml.etree.ElementTree as ET
    import xmlschema
    from amerimed import CLAIMS
    xsd = """<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:simpleType name="Money"><xs:restriction base="xs:decimal"><xs:minInclusive value="0"/>
        <xs:fractionDigits value="2"/></xs:restriction></xs:simpleType>
      <xs:element name="batch"><xs:complexType><xs:sequence>
        <xs:element name="header"><xs:complexType><xs:sequence>
          <xs:element name="id" type="xs:string"/><xs:element name="created" type="xs:dateTime"/>
          <xs:element name="count" type="xs:nonNegativeInteger"/></xs:sequence></xs:complexType></xs:element>
        <xs:element name="claim" maxOccurs="unbounded"><xs:complexType><xs:sequence>
          <xs:element name="payer"><xs:simpleType><xs:restriction base="xs:string">
            <xs:enumeration value="Medicare"/><xs:enumeration value="Medicaid"/><xs:enumeration value="Aetna"/>
            <xs:enumeration value="Cigna"/></xs:restriction></xs:simpleType></xs:element>
          <xs:element name="billed" type="Money"/><xs:element name="paid" type="Money"/>
          <xs:element name="status"><xs:simpleType><xs:restriction base="xs:string"><xs:enumeration value="Paid"/>
            <xs:enumeration value="Denied"/><xs:enumeration value="Pending"/></xs:restriction></xs:simpleType></xs:element>
        </xs:sequence>
        <xs:attribute name="id" use="required"><xs:simpleType><xs:restriction base="xs:string">
          <xs:pattern value="C-\\d{4}"/></xs:restriction></xs:simpleType></xs:attribute>
        </xs:complexType></xs:element></xs:sequence></xs:complexType></xs:element></xs:schema>"""
    schema = xmlschema.XMLSchema(xsd)

    def build(claims):
        root = ET.Element("batch")
        h = ET.SubElement(root, "header")
        for tag, val in (("id", "B-001"), ("created", "2024-04-01T08:00:00"), ("count", str(len(claims)))):
            ET.SubElement(h, tag).text = val
        for c in claims:
            el = ET.SubElement(root, "claim", id=c["claim_id"])
            for tag in ("payer", "billed", "paid", "status"):
                ET.SubElement(el, tag).text = f"{c[tag]:.2f}" if isinstance(c[tag], float) else c[tag]
        return ET.tostring(root, encoding="unicode")

    print(schema.is_valid(build(CLAIMS)))
    broken = [dict(c) for c in CLAIMS]
    broken[0]["claim_id"], broken[1]["payer"], broken[2]["status"] = "X-1", "Acme", "Lost"
    print([e.path for e in schema.iter_errors(build(broken))])

@T.q(A, "Round trip with types", """
Decode an XML document to Python with `to_dict(..., decimal_type=float)` and dates kept as strings, modify the data (add a patient), encode it
back with the schema and re-validate. Show that encoding invalid data raises.""")
def _():
    import xml.etree.ElementTree as ET
    import xmlschema
    xsd, xml = _files()
    schema = xmlschema.XMLSchema(xsd)
    data = schema.to_dict(xml)
    data["patient"].append({"@id": 103, "@state": "IL", "name": "Aisha Khan", "dob": "1992-07-25", "insurance": "Cigna"})
    text = ET.tostring(schema.encode(data), encoding="unicode")
    print(schema.is_valid(text), text.count("<patient "))
    data["patient"][0]["@state"] = "Texas"
    try:
        schema.encode(data)
    except xmlschema.XMLSchemaValidationError as e:
        print("encode rejected:", e.reason[:60])

@T.q(A, "Schema evolution", """
Version 2 of the patient schema adds an optional `<phone>` and makes `<insurance>` optional. Show v1 documents are valid under v2
(backward compatible) but some v2 documents are invalid under v1.""")
def _():
    import xmlschema
    v1 = xmlschema.XMLSchema(PATIENT_XSD)
    v2_xsd = PATIENT_XSD.replace('<xs:element name="insurance" type="xs:string"/>',
                                 '<xs:element name="insurance" type="xs:string" minOccurs="0"/>'
                                 '<xs:element name="phone" type="xs:string" minOccurs="0"/>')
    v2 = xmlschema.XMLSchema(v2_xsd)
    v2_doc = GOOD_XML.replace("<insurance>Medicare</insurance>", "<phone>512-555-0101</phone>")
    print("v1 doc under v2:", v2.is_valid(GOOD_XML), "| v2 doc under v1:", v1.is_valid(v2_doc), "| v2 doc under v2:", v2.is_valid(v2_doc))

@T.q(A, "Assertions (XSD 1.1)", """
Use XSD 1.1 (`xmlschema.XMLSchema11`) `xs:assert` to require `paid <= billed` inside a claim — a cross-field rule XSD 1.0 cannot express.""")
def _():
    import xmlschema
    schema = xmlschema.XMLSchema11("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:element name="claim"><xs:complexType><xs:sequence>
        <xs:element name="billed" type="xs:decimal"/><xs:element name="paid" type="xs:decimal"/></xs:sequence>
        <xs:assert test="paid le billed"/>
      </xs:complexType></xs:element></xs:schema>""")
    print(schema.is_valid("<claim><billed>180</billed><paid>144</paid></claim>"),
          schema.is_valid("<claim><billed>180</billed><paid>200</paid></claim>"))

@T.q(A, "Imports and includes", """
Split a schema into two files: `common.xsd` (simple types StateCode, Money) and `claim.xsd` that `xs:include`s it. Validate a claim
document using the main schema file.""")
def _():
    import xmlschema
    open("common.xsd", "w").write("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:simpleType name="Money"><xs:restriction base="xs:decimal"><xs:minInclusive value="0"/></xs:restriction></xs:simpleType>
    </xs:schema>""")
    open("claim.xsd", "w").write("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:include schemaLocation="common.xsd"/>
      <xs:element name="claim"><xs:complexType><xs:sequence><xs:element name="paid" type="Money"/></xs:sequence>
      </xs:complexType></xs:element></xs:schema>""")
    schema = xmlschema.XMLSchema("claim.xsd")
    print(schema.is_valid("<claim><paid>10.50</paid></claim>"), schema.is_valid("<claim><paid>-1</paid></claim>"))

@T.q(A, "Converting XSD to documentation", """
Generate a Markdown data dictionary from `patient.xsd` by walking the schema: element/attribute name, type, required/optional, and
restrictions (pattern) where available.""")
def _():
    import xmlschema
    xsd, _ = _files()
    schema = xmlschema.XMLSchema(xsd)
    patient = schema.elements["patients"].type.content[0]
    lines = ["| Field | Type | Required |", "|---|---|---|"]
    for e in patient.type.content:
        lines.append(f"| {e.name} | {e.type.local_name} | {'yes' if e.min_occurs else 'no'} |")
    for name, attr in patient.type.attributes.items():
        pattern = getattr(attr.type, "patterns", None)
        extra = f" pattern {pattern.regexps[0]}" if pattern else ""
        lines.append(f"| @{name} | {attr.type.local_name}{extra} | {'yes' if attr.use == 'required' else 'no'} |")
    print("\n".join(lines))

@T.q(A, "Comparing with JSON Schema", """
Express the same patient rules in XSD and in JSON Schema, validate equivalent good/bad records in both formats, and show the results agree.""")
def _():
    import jsonschema
    import xmlschema
    xsd, _ = _files()
    xml_schema = xmlschema.XMLSchema(xsd)
    json_schema = jsonschema.Draft202012Validator({
        "type": "object", "required": ["id", "state", "name", "dob", "insurance"],
        "properties": {"id": {"type": "integer", "minimum": 1}, "state": {"type": "string", "pattern": "^[A-Z]{2}$"},
                       "dob": {"type": "string", "format": "date"}}}, format_checker=jsonschema.FormatChecker())
    records = [{"id": 101, "state": "TX", "name": "Maria", "dob": "1984-03-12", "insurance": "Medicare"},
               {"id": 102, "state": "ny", "name": "James", "dob": "1959-11-02", "insurance": "Aetna"},
               {"id": 103, "state": "IL", "name": "Aisha", "dob": "1992-13-25", "insurance": "Cigna"}]
    for r in records:
        xml = (f'<patients><patient id="{r["id"]}" state="{r["state"]}"><name>{r["name"]}</name><dob>{r["dob"]}</dob>'
               f'<insurance>{r["insurance"]}</insurance></patient></patients>')
        print(r["id"], xml_schema.is_valid(xml), json_schema.is_valid(r))

@T.q(A, "Error translation", """
Translate low-level XSD errors into business messages for the intake team using a mapping from the failing element/attribute name to a
friendly text; fall back to the raw reason.""")
def _():
    import xmlschema
    friendly = {"dob": "Date of birth must be a real date (YYYY-MM-DD).", "state": "State must be a 2-letter code like TX.",
                "id": "Patient ID must be a positive number."}
    bad = GOOD_XML.replace("1984-03-12", "1984-02-31").replace('state="NY"', 'state="N.Y."').replace('id="101"', 'id="0"')
    xsd, xml = _files(bad)
    for e in xmlschema.XMLSchema(xsd).iter_errors(xml):
        name = e.path.rsplit("/", 1)[-1].lstrip("@") if e.path else ""
        attr = next((a for a in friendly if a in (e.reason or "")), None)
        print(friendly.get(name) or friendly.get(attr) or e.reason)

@T.q(A, "Streaming validation", """
Validate a 20,000-patient file in chunks: use `ET.iterparse` to extract each `<patient>` and validate it against the `patient` element
declaration (`schema.validate(element, path=...)` via `xmlschema.XMLSchema` with a per-patient wrapper), collecting failures without loading
the whole tree.""")
def _():
    import xml.etree.ElementTree as ET
    import xmlschema
    xsd, _ = _files()
    schema = xmlschema.XMLSchema(xsd)
    with open("big.xml", "w") as f:
        f.write("<patients>")
        for i in range(1, 20_001):
            dob = "2000-02-30" if i % 5000 == 0 else "2000-01-01"
            f.write(f'<patient id="{i}" state="TX"><name>P{i}</name><dob>{dob}</dob><insurance>Aetna</insurance></patient>')
        f.write("</patients>")
    bad = []
    for _, el in ET.iterparse("big.xml"):
        if el.tag == "patient":
            wrapper = ET.Element("patients")
            wrapper.append(el)
            if not schema.is_valid(wrapper):
                bad.append(el.get("id"))
            el.clear()
    print(bad)

@T.q(A, "Generating XSD from samples", """
Infer a minimal XSD from sample XML: for each child element of `<patient>`, choose `xs:integer`, `xs:date`, `xs:decimal` or `xs:string` from the
sample values, mark it optional if missing in any sample. Validate the samples against the generated schema.""")
def _():
    import re
    import xml.etree.ElementTree as ET
    import xmlschema
    samples = ET.fromstring("""<patients><patient><age>40</age><dob>1984-03-12</dob><weight>68.5</weight><name>Maria</name></patient>
      <patient><age>64</age><dob>1959-11-02</dob><name>James</name></patient></patients>""")

    def infer(values):
        if all(re.fullmatch(r"-?\d+", v) for v in values):
            return "xs:integer"
        if all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", v) for v in values):
            return "xs:date"
        if all(re.fullmatch(r"-?\d+(\.\d+)?", v) for v in values):
            return "xs:decimal"
        return "xs:string"

    order, values = [], {}
    for p in samples:
        for c in p:
            if c.tag not in values:
                order.append(c.tag)
            values.setdefault(c.tag, []).append(c.text)
    n = len(samples)
    elements = "".join(f'<xs:element name="{t}" type="{infer(values[t])}"{"" if len(values[t]) == n else " minOccurs=\"0\""}/>'
                       for t in order)
    xsd = ('<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"><xs:element name="patients"><xs:complexType><xs:sequence>'
           f'<xs:element name="patient" maxOccurs="unbounded"><xs:complexType><xs:sequence>{elements}</xs:sequence></xs:complexType>'
           "</xs:element></xs:sequence></xs:complexType></xs:element></xs:schema>")
    print(elements)
    print(xmlschema.XMLSchema(xsd).is_valid(ET.tostring(samples, encoding="unicode")))

@T.q(A, "Contract tests", """
Write contract tests for an XML export function: for a list of edge-case patients (None email, accented names, 1 record, 0 records) generate
XML with ElementTree and assert each export validates against the schema. Print pass/fail per case. (Should 0 records pass?)""")
def _():
    import xml.etree.ElementTree as ET
    import xmlschema
    from amerimed import PATIENTS
    xsd, _ = _files()
    schema = xmlschema.XMLSchema(xsd)

    def export(patients):
        root = ET.Element("patients")
        for p in patients:
            el = ET.SubElement(root, "patient", id=str(p["patient_id"]), state=p["state"])
            for tag in ("name", "dob", "insurance", "email"):
                if p.get(tag) is not None:
                    ET.SubElement(el, tag).text = p[tag]
        return ET.tostring(root, encoding="unicode")

    cases = {"none email": [PATIENTS[3]], "accents": [{**PATIENTS[0], "name": "José Müller"}],
             "single": PATIENTS[:1], "empty": []}
    for name, data in cases.items():
        print(name, "PASS" if schema.is_valid(export(data)) else "FAIL")
    # "empty" fails: the schema requires at least one <patient> (maxOccurs unbounded, minOccurs defaults to 1)

@T.q(A, "Performance", """
Compare validation speed of building the schema once vs re-loading `patient.xsd` for each of 200 small documents. Print whether caching
the schema object was much faster.""")
def _():
    import timeit
    import xmlschema
    xsd, _ = _files()
    docs = [GOOD_XML] * 200
    cached = xmlschema.XMLSchema(xsd)
    t_cached = timeit.timeit(lambda: [cached.is_valid(d) for d in docs], number=1)
    t_reload = timeit.timeit(lambda: [xmlschema.XMLSchema(xsd).is_valid(d) for d in docs[:20]], number=1) * 10
    print("cached schema much faster:", t_cached * 3 < t_reload)

@T.q(A, "Data conversion pipeline", """
Build a pipeline: CSV (from PATIENTS) -> validated XML -> decoded dict via schema -> JSON. Reject CSV rows that would produce invalid XML
(validate each row's element individually) and report them.""")
def _():
    import csv
    import json
    import xml.etree.ElementTree as ET
    import xmlschema
    from amerimed import PATIENTS
    rows = PATIENTS + [{**PATIENTS[0], "patient_id": 0}, {**PATIENTS[1], "patient_id": 109, "dob": "1990-02-30"}]
    with open("p.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(PATIENTS[0]))
        w.writeheader()
        w.writerows(rows)
    xsd, _ = _files()
    schema = xmlschema.XMLSchema(xsd)
    root, rejected = ET.Element("patients"), []
    with open("p.csv", newline="") as f:
        for row in csv.DictReader(f):
            el = ET.Element("patient", id=row["patient_id"], state=row["state"])
            for tag in ("name", "dob", "insurance", "email"):
                if row[tag]:
                    ET.SubElement(el, tag).text = row[tag]
            wrapper = ET.Element("patients")
            wrapper.append(el)
            (root.append(el) if schema.is_valid(wrapper) else rejected.append(row["patient_id"]))
    data = schema.to_dict(ET.tostring(root, encoding="unicode"))
    print(len(data["patient"]), rejected, json.dumps(data["patient"][0], default=str)[:80])

@T.q(A, "Derived types", """
Use type derivation: a base complexType `EncounterType` (id, date) and two extensions `InpatientType` (adds admit/discharge dates) and
`EmergencyType` (adds triage level 1-5). Validate documents that use `xsi:type` to pick the derived type, including an invalid triage level.""")
def _():
    import xmlschema
    schema = xmlschema.XMLSchema("""<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:complexType name="EncounterType"><xs:sequence><xs:element name="date" type="xs:date"/></xs:sequence>
        <xs:attribute name="id" type="xs:integer" use="required"/></xs:complexType>
      <xs:complexType name="InpatientType"><xs:complexContent><xs:extension base="EncounterType"><xs:sequence>
        <xs:element name="discharge" type="xs:date"/></xs:sequence></xs:extension></xs:complexContent></xs:complexType>
      <xs:complexType name="EmergencyType"><xs:complexContent><xs:extension base="EncounterType"><xs:sequence>
        <xs:element name="triage"><xs:simpleType><xs:restriction base="xs:integer"><xs:minInclusive value="1"/>
          <xs:maxInclusive value="5"/></xs:restriction></xs:simpleType></xs:element></xs:sequence></xs:extension>
      </xs:complexContent></xs:complexType>
      <xs:element name="encounters"><xs:complexType><xs:sequence>
        <xs:element name="encounter" type="EncounterType" maxOccurs="unbounded"/></xs:sequence></xs:complexType></xs:element>
    </xs:schema>""")
    xsi = 'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"'

    def doc(triage):
        return (f'<encounters {xsi}><encounter id="1002" xsi:type="InpatientType"><date>2024-01-09</date>'
                f'<discharge>2024-01-14</discharge></encounter><encounter id="1003" xsi:type="EmergencyType">'
                f"<date>2024-01-15</date><triage>{triage}</triage></encounter></encounters>")

    print(schema.is_valid(doc(2)), schema.is_valid(doc(7)))

@T.q(A, "Security", """
Load schemas only from trusted local paths: `xmlschema` can fetch remote schema imports. Show how to restrict it with
`allow="local"` (or `"sandbox"`) and that a schema importing a remote URL is refused.""")
def _():
    import xmlschema
    remote = """<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
      <xs:include schemaLocation="https://example.com/evil.xsd"/>
      <xs:element name="x" type="xs:string"/></xs:schema>"""
    open("remote.xsd", "w").write(remote)
    try:
        xmlschema.XMLSchema("remote.xsd", allow="local")
        print("loaded (include ignored)")
    except (xmlschema.XMLResourceError, xmlschema.XMLSchemaException) as e:
        print("refused:", type(e).__name__)


# ---------------- Expert ----------------
@T.q(E, "Identity constraints (xs:key, xs:keyref and xs:unique)", """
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
```""")
def _():
    import xml.etree.ElementTree as ET
    import xmlschema
    from amerimed import PATIENTS, ENCOUNTERS

    HOSPITAL_XSD = """<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
  <xs:element name="hospital">
    <xs:complexType>
      <xs:sequence>
        <xs:element name="patients"><xs:complexType><xs:sequence>
          <xs:element name="patient" maxOccurs="unbounded"><xs:complexType>
            <xs:attribute name="id" type="xs:int" use="required"/>
            <xs:attribute name="name" type="xs:string" use="required"/>
          </xs:complexType></xs:element>
        </xs:sequence></xs:complexType></xs:element>
        <xs:element name="encounters"><xs:complexType><xs:sequence>
          <xs:element name="encounter" maxOccurs="unbounded"><xs:complexType>
            <xs:attribute name="id" type="xs:int" use="required"/>
            <xs:attribute name="patient" type="xs:int" use="required"/>
          </xs:complexType></xs:element>
        </xs:sequence></xs:complexType></xs:element>
      </xs:sequence>
    </xs:complexType>
    <xs:key name="patientKey"><xs:selector xpath="patients/patient"/><xs:field xpath="@id"/></xs:key>
    <xs:keyref name="encounterPatient" refer="patientKey">
      <xs:selector xpath="encounters/encounter"/><xs:field xpath="@patient"/>
    </xs:keyref>
    <xs:unique name="encounterId"><xs:selector xpath="encounters/encounter"/><xs:field xpath="@id"/></xs:unique>
  </xs:element>
</xs:schema>"""

    def build_doc(patients, encounters):
        root = ET.Element("hospital")
        ps, es = ET.SubElement(root, "patients"), ET.SubElement(root, "encounters")
        for p in patients:
            ET.SubElement(ps, "patient", id=str(p["patient_id"]), name=p["name"])
        for e in encounters:
            ET.SubElement(es, "encounter", id=str(e["encounter_id"]), patient=str(e["patient_id"]))
        return ET.tostring(root, encoding="unicode")

    def constraint_errors(schema, xml_text):
        import re
        out = []
        for err in schema.iter_errors(xml_text):
            print(err.reason)  # e.g. "duplicated value (101,) for XsdKey(name='patientKey')"
            value = re.search(r"\(([^,)]+),?\)", err.reason).group(1)
            name = re.search(r"name='(\w+)'", err.reason).group(1)
            out.append(("duplicate" if "duplicated" in err.reason else "missing", name, value))
        return out

    schema = xmlschema.XMLSchema(HOSPITAL_XSD)
    assert schema.is_valid(build_doc(PATIENTS[:3], ENCOUNTERS[:3]))
    bad = build_doc(PATIENTS[:3] + PATIENTS[:1],
                    ENCOUNTERS[:3] + [dict(ENCOUNTERS[0], encounter_id=1100, patient_id=999), ENCOUNTERS[1]])
    found = constraint_errors(schema, bad)
    assert found == [("duplicate", "patientKey", "101"), ("duplicate", "encounterId", "1002"),
                     ("missing", "patientKey", "999")]


@T.q(E, "XSD 1.1 assertions (cross-field rules)", """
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
```""")
def _():
    import xml.etree.ElementTree as ET
    import xmlschema
    from amerimed import CLAIMS

    CLAIM_XSD = """<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"
           xmlns:vc="http://www.w3.org/2007/XMLSchema-versioning" vc:minVersion="1.1">
  <xs:element name="claim">
    <xs:complexType>
      <xs:sequence>
        <xs:element name="billed" type="xs:decimal"/>
        <xs:element name="paid" type="xs:decimal"/>
        <xs:element name="status">
          <xs:simpleType><xs:restriction base="xs:string">
            <xs:enumeration value="Paid"/><xs:enumeration value="Denied"/><xs:enumeration value="Pending"/>
          </xs:restriction></xs:simpleType>
        </xs:element>
        <xs:element name="denialCode" type="xs:string" minOccurs="0"/>
      </xs:sequence>
      <xs:attribute name="id" type="xs:string" use="required"/>
      <xs:assert test="paid le billed"/>
      <xs:assert test="if (status = 'Denied') then (paid = 0 and exists(denialCode)) else true()"/>
    </xs:complexType>
  </xs:element>
</xs:schema>"""

    def claim_xml(c):
        root = ET.Element("claim", id=c["claim_id"])
        for f in ("billed", "paid", "status", "denialCode"):
            if f in c:
                ET.SubElement(root, f).text = str(c[f])
        return ET.tostring(root, encoding="unicode")

    def failing(schema, claims):
        return [c["claim_id"] for c in claims if not schema.is_valid(claim_xml(c))]

    schema = xmlschema.XMLSchema11(CLAIM_XSD)
    bad = [dict(CLAIMS[0], claim_id="C-9001", paid=999.0), dict(CLAIMS[2], claim_id="C-9002", paid=10.0)]
    for err in schema.iter_errors(claim_xml(bad[0])):
        print(err.reason)
    assert failing(schema, CLAIMS + bad) == ["C-5003", "C-5008", "C-9001", "C-9002"]
    assert failing(schema, [dict(c, denialCode="CO-97") if c["status"] == "Denied" else c for c in CLAIMS]) == []


@T.q(E, "Decoding XML to dicts (lax mode and round-trip encoding)", """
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
```""")
def _():
    import xml.etree.ElementTree as ET
    import xmlschema
    from amerimed import ENCOUNTERS

    ENC_XSD = '''<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">
  <xs:element name="encounters"><xs:complexType><xs:sequence>
    <xs:element name="encounter" maxOccurs="unbounded"><xs:complexType><xs:sequence>
      <xs:element name="date" type="xs:date"/>
      <xs:element name="charge" type="xs:decimal" minOccurs="0"/>
    </xs:sequence><xs:attribute name="id" type="xs:int" use="required"/></xs:complexType></xs:element>
  </xs:sequence></xs:complexType></xs:element>
</xs:schema>'''

    root = ET.Element("encounters")
    for e in ENCOUNTERS[:4]:
        el = ET.SubElement(root, "encounter", id=str(e["encounter_id"]))
        ET.SubElement(el, "date").text = e["date"]
        if e["charge"] is not None:
            ET.SubElement(el, "charge").text = str(e["charge"])
    bad = ET.SubElement(root, "encounter", id="x9")
    ET.SubElement(bad, "date").text = "2024-02-30"
    feed = ET.tostring(root, encoding="unicode")

    schema = xmlschema.XMLSchema(ENC_XSD)

    def decode_lax(schema, xml_text):
        return schema.decode(xml_text, validation="lax", decimal_type=float)

    def clean(data):
        def ok(e):
            return isinstance(e.get("@id"), int) and isinstance(e.get("date"), str)
        return {**data, "encounter": [e for e in data["encounter"] if ok(e)]}

    data, errors = decode_lax(schema, feed)
    for err in errors:
        print("lax error:", err.reason)
    assert len(errors) == 2
    good = clean(data)
    print(good["encounter"][:2])
    assert [e["@id"] for e in good["encounter"]] == [1001, 1002, 1003, 1004]
    assert good["encounter"][2]["charge"] == 1250.5
    assert schema.is_valid(schema.encode(good))


@T.q(E, "Validating with XMLSchema (error report with line numbers)", """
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
```""")
def _():
    import xmlschema
    from amerimed import PATIENTS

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

    rows = [dict(p) for p in PATIENTS[:5]]
    rows[2]["dob"] = "25/07/1992"
    rows[3]["state"] = "ca"
    rows[4]["patient_id"] = "abc"
    lines = ["<patients>"]
    for p in rows:
        lines += [f'  <patient id="{p["patient_id"]}">', f"    <name>{p['name']}</name>",
                  f"    <dob>{p['dob']}</dob>", f"    <state>{p['state']}</state>", "  </patient>"]
    lines.append("</patients>")
    with open("patients.xml", "w") as f:
        f.write("\n".join(lines) + "\n")

    def line_index(path):
        import xml.parsers.expat
        parser = xml.parsers.expat.ParserCreate()
        stack, counts, index = [], [{}], {}

        def start(name, attrs):
            seen = counts[-1]
            seen[name] = seen.get(name, 0) + 1
            stack.append(f"{name}[{seen[name]}]")
            counts.append({})
            index["/" + "/".join(stack).replace("[1]", "")] = parser.CurrentLineNumber

        def end(name):
            stack.pop()
            counts.pop()

        parser.StartElementHandler, parser.EndElementHandler = start, end
        with open(path, "rb") as f:
            parser.ParseFile(f)
        return index

    def xml_report(schema, path):
        lines = line_index(path)
        return [f"line {lines.get(err.path.replace('[1]', ''), '?')}: {err.path}: {err.reason}"
                for err in schema.iter_errors(path)]

    report = xml_report(xmlschema.XMLSchema(PAT_XSD), "patients.xml")
    print("\n".join(report))
    assert [r.split(":")[0] for r in report] == ["line 14", "line 20", "line 22"]
    assert "/patients/patient[3]/dob" in report[0] and "/patients/patient[4]/state" in report[1]


@T.q(E, "Schema composition (xs:import with namespaces)", """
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
```""")
def _():
    import xmlschema
    from pathlib import Path
    from amerimed import CLAIMS

    Path("common.xsd").write_text('''<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"
           targetNamespace="https://amerimed.example/common" elementFormDefault="qualified">
  <xs:simpleType name="StateCode"><xs:restriction base="xs:string"><xs:pattern value="[A-Z]{2}"/></xs:restriction></xs:simpleType>
  <xs:simpleType name="Money"><xs:restriction base="xs:decimal">
    <xs:minInclusive value="0"/><xs:fractionDigits value="2"/></xs:restriction></xs:simpleType>
</xs:schema>''')
    Path("claims.xsd").write_text('''<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"
           xmlns:c="https://amerimed.example/common" xmlns="https://amerimed.example/claims"
           targetNamespace="https://amerimed.example/claims" elementFormDefault="qualified">
  <xs:import namespace="https://amerimed.example/common" schemaLocation="common.xsd"/>
  <xs:element name="claims"><xs:complexType><xs:sequence>
    <xs:element name="claim" maxOccurs="unbounded"><xs:complexType><xs:sequence>
      <xs:element name="payer" type="xs:string"/>
      <xs:element name="billed" type="c:Money"/>
      <xs:element name="paid" type="c:Money"/>
    </xs:sequence><xs:attribute name="id" type="xs:string" use="required"/></xs:complexType></xs:element>
  </xs:sequence></xs:complexType></xs:element>
</xs:schema>''')

    def claims_doc(claims):
        body = "".join(f'<claim id="{c["claim_id"]}"><payer>{c["payer"]}</payer><billed>{c["billed"]:.2f}</billed>'
                       f'<paid>{c["paid"]:.2f}</paid></claim>' for c in claims)
        return f'<claims xmlns="https://amerimed.example/claims">{body}</claims>'

    schema = xmlschema.XMLSchema("claims.xsd")
    assert schema.is_valid(claims_doc(CLAIMS[:3]))
    errors = list(schema.iter_errors(claims_doc([dict(CLAIMS[0], paid=-1)])))
    print(errors[0].reason)
    assert len(errors) == 1 and "greater or equal" in errors[0].reason
    assert "https://amerimed.example/common" in schema.maps.namespaces
