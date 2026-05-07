from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import sys

sys.stdout.reconfigure(encoding="utf-8")

DOCX = Path(r"E:\HPC\others - 副本.docx")
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
W = "{%s}" % NS["w"]


def para_text(para):
    return "".join((t.text or "") for t in para.findall(".//w:t", NS)).strip()


def para_style(para):
    ppr = para.find("w:pPr", NS)
    if ppr is None:
        return None
    ps = ppr.find("w:pStyle", NS)
    if ps is None:
        return None
    return ps.attrib.get(W + "val")


with ZipFile(DOCX) as z:
    xml = z.read("word/document.xml")

root = ET.fromstring(xml)
paras = []
for idx, para in enumerate(root.findall(".//w:body/w:p", NS)):
    text = para_text(para)
    if text:
        paras.append((idx, para_style(para), text))

print("--- FIRST 220 NONEMPTY PARAGRAPHS ---")
for idx, style, text in paras[:220]:
    print(f"{idx}\t{style}\t{text[:240]}")

print("--- HEADING-LIKE PARAGRAPHS ---")
for idx, style, text in paras:
    looks_numbered = len(text) >= 3 and text[0].isdigit() and "." in text[:8]
    if (style and ("Heading" in style or style.startswith("Heading"))) or looks_numbered:
        print(f"{idx}\t{style}\t{text[:240]}")
