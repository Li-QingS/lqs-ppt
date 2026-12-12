"""Local reading aid. Python 3.10+. PDF requires PyMuPDF."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def word(doc):
    root = ET.fromstring(doc.read("word/document.xml"))
    for index, para in enumerate(root.iterfind(".//{*}p"), 1):
        value = "".join(t.text or "" for t in para.iterfind(".//{*}t")).strip()
        if value:
            yield {"paragraph": index, "text": value}


def slides(doc):
    rels = ET.fromstring(doc.read("ppt/_rels/presentation.xml.rels"))
    targets = {r.get("Id"): r.get("Target") for r in rels
               if r.get("Type", "").endswith("/slide")}
    listing = ET.fromstring(doc.read("ppt/presentation.xml"))
    size = listing.find("{*}sldSz")
    if size is not None:
        yield {"canvas_emu": [int(size.get(k)) for k in ("cx", "cy")]}
    for index, node in enumerate(listing.findall("./{*}sldIdLst/{*}sldId"), 1):
        rid = next(v for k, v in node.attrib.items() if k.endswith("}id"))
        target = targets[rid]
        part = target.lstrip("/") if target.startswith("/") else "ppt/" + target
        root = ET.fromstring(doc.read(part))
        text = ["".join(t.text or "" for t in p.iterfind(".//{*}t"))
                for p in root.iterfind(".//{*}p")]
        palette = Counter(c.get("val") for c in root.iterfind(".//{*}srgbClr")
                          if re.fullmatch("[0-9A-Fa-f]{6}", c.get("val", "")))
        fonts = {el.get("typeface") for el in root.iter() if el.get("typeface")}
        yield {"slide": index, "text": [t for t in text if t.strip()],
               "direct_colors": dict(palette.most_common()), "fonts": sorted(fonts)}


def read_source(source, previews):
    ext = source.suffix.lower()
    if ext == ".pdf":
        import pymupdf
        with pymupdf.open(source) as pdf:
            for page in pdf:
                index = page.number + 1
                record = {"page": index, "text": page.get_text().strip()}
                if previews:
                    scale = min(2, 1320 / max(page.rect.width, page.rect.height))
                    name = f"page-{index:03d}.png"
                    page.get_pixmap(matrix=pymupdf.Matrix(scale, scale)).save(previews / name)
                    record["preview"] = name
                yield record
    elif ext in {".docx", ".pptx"}:
        with ZipFile(source) as doc:
            yield from (word(doc) if ext == ".docx" else slides(doc))
    else:
        raise ValueError("Supported formats: .docx, .pptx, .pdf")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("output", type=Path, help="New directory, one per source")
    ap.add_argument("--render", action="store_true", help="Also render PDF pages")
    args = ap.parse_args()
    if not args.source.is_file():
        ap.error("Source is not a file")
    if args.render and args.source.suffix.lower() != ".pdf":
        ap.error("--render requires PDF input")
    args.output.mkdir(parents=True, exist_ok=False)
    records = list(read_source(args.source, args.output if args.render else None))
    with (args.output / "index.json").open("x", encoding="utf-8") as out:
        json.dump({"source": args.source.name, "records": records}, out,
                  ensure_ascii=False, indent=2)
    print(f"Indexed {len(records)} records")


if __name__ == "__main__":
    main()
