"""Validate ordered slide PNGs, build a bookmarked PDF and a delivery-only ZIP."""
import argparse
import hashlib
import json
import math
import shutil
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pymupdf
from PIL import Image


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inspect_manifest(path, draft):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    pages = data["pages"]
    if not isinstance(pages, list) or not pages:
        raise ValueError("pages must be a non-empty list")
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        raise ValueError("Missing deck title")
    width, height = data.get("page_pt", [960, 540])
    if not all(isinstance(x, (int, float)) and math.isfinite(x) and 0 < x <= 14400
               for x in (width, height)):
        raise ValueError("Invalid page_pt")
    seen = set()
    items = []
    for i, page in enumerate(pages, 1):
        if page["number"] != i:
            raise ValueError(f"Expected page {i} in manifest order")
        for key in ("title", "file", "claim", "source", "kind"):
            if not isinstance(page.get(key), str) or not page[key].strip():
                raise ValueError(f"Page {i}: missing {key}")
        source = (path.parent / page["file"]).resolve(strict=True)
        if source in seen:
            raise ValueError(f"Page {i}: repeated file")
        seen.add(source)
        sha = digest(source.read_bytes())
        if not draft and (page.get("review") != "passed" or page.get("sha256") != sha):
            raise ValueError(f"Page {i}: review missing or PNG changed since review")
        with Image.open(source) as img:
            if img.format != "PNG" or getattr(img, "is_animated", False):
                raise ValueError(f"Page {i}: expected a static PNG")
            img.verify()
        with Image.open(source) as img:
            if img.mode not in ("RGB", "RGBA", "L") or (
                    img.mode == "RGBA" and img.getchannel("A").getextrema() != (255, 255)):
                raise ValueError(f"Page {i}: supply an opaque RGB, RGBA or grayscale slide")
            w, h = img.size
            if abs(w / h / (width / height) - 1) > 0.01:
                raise ValueError(f"Page {i}: aspect ratio differs by more than 1%")
            rgb_hash = digest(img.convert("RGB").tobytes())
        items.append((source, {"number": i, "file": f"PNG/{i:03d}.png", "sha256": sha,
                               "pixels": [w, h], "rgb_sha256": rgb_hash}))
    return data, items, width, height


def build(manifest, dest, draft):
    if dest.exists():
        raise FileExistsError(f"Use a new output directory: {dest}")
    data, items, width, height = inspect_manifest(manifest, draft)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        work = Path(temp) / "build"
        (work / "PNG").mkdir(parents=True)
        name = "preview" if draft else "deck"
        pdf_path = work / (name + ".pdf")
        toc = []
        with pymupdf.open() as pdf:
            pdf.set_metadata({"title": data["title"]})
            for info, (src, row) in zip(data["pages"], items):
                copy = work / row["file"]
                shutil.copyfile(src, copy)
                if digest(copy.read_bytes()) != row["sha256"]:
                    raise ValueError(f"Source changed while packaging page {row['number']}")
                page = pdf.new_page(width=width, height=height)
                page.insert_image(page.rect, filename=str(copy), keep_proportion=True)
                toc.append([1, info["title"], row["number"]])
            pdf.set_toc(toc)
            pdf.save(pdf_path, deflate=True)
        with pymupdf.open(pdf_path) as pdf:
            if len(pdf) != len(items) or pdf.get_toc() != toc:
                raise ValueError("PDF page count or outline mismatch")
            for page, (_, row) in zip(pdf, items):
                imgs = page.get_images()
                if len(imgs) != 1:
                    raise ValueError(f"Unexpected PDF objects on page {row['number']}")
                pix = pymupdf.Pixmap(pdf, imgs[0][0])
                if pix.colorspace.n != 3:
                    pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
                if [pix.width, pix.height] != row["pixels"] or digest(pix.samples) != row["rgb_sha256"]:
                    raise ValueError(f"Embedded image mismatch on page {row['number']}")
                if draft:
                    (work / "rendered").mkdir(exist_ok=True)
                    page.get_pixmap(matrix=pymupdf.Matrix(1.4, 1.4)).save(
                        work / "rendered" / f"{row['number']:03d}.png")
        if not draft:
            # Explicit allowlist keeps reports, references and private prompts outside the ZIP.
            members = [pdf_path.name] + [row["file"] for _, row in items]
            archive = work / "deck.zip"
            with ZipFile(archive, "x", compression=ZIP_DEFLATED) as z:
                for member in members:
                    z.write(work / member, member)
            with ZipFile(archive) as z:
                if z.namelist() != members or z.testzip() is not None:
                    raise ValueError("Invalid ZIP inventory or CRC")
        audit = {"mode": name, "page_count": len(items), "pdf_sha256": digest(pdf_path.read_bytes()),
                 "embedded_rgb_verified": True, "pages": [row for _, row in items]}
        (work / "audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
        work.rename(dest)
    print(f"{name}: {len(items)} pages, embedded RGB verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--draft", action="store_true", help="Render for review, no release ZIP")
    args = parser.parse_args()
    build(args.manifest, args.output, args.draft)
