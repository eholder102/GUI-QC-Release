"""Locate and fill blank fields on Jetpack specification PDF templates."""
import re
from pathlib import Path
import pymupdf as fitz

# Each field is constrained to the section where it actually belongs.
LOT = r"lot\s*(?:no\.?|number|num\.?|#)"
VENDOR_LOT = rf"(?:vendor|supplier)(?:['’]s)?\s*{LOT}"
EXPIRATION = r"(?:expiration|expiry|exp\.?)\s*date"
PATTERNS = {
    "batch_id": (rf"^\s*(?:{LOT}|batch\s*(?:id|no\.?|number|#))\s*:", rf"(?:{LOT}|batch\s*(?:id|no\.?|number|#))"),
    "time": (r"^\s*sample\s+received\s*:", r"\btime"),
    "receiving_date": (r"^\s*sample\s+received\s*:", r"\bdate"),
    "vendor": (r"^\s*(?:vendor|supplier)\s*:", r"^\s*(?:vendor|supplier)"),
    "vendor_lot": (r"^\s*(?:vendor|supplier)\s*:", VENDOR_LOT),
    "expiration_date": (rf"^\s*{EXPIRATION}\s*:", rf"^\s*{EXPIRATION}"),
    "release_date": (r"^\s*tested\s+and\s+released\s+by\s*:", r"\bdate"),
}

def find_pdf_fields(page):
    """Return each field's existing blank extent and printed baseline."""
    matches = {name: [] for name in PATTERNS}
    seen = set()
    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            if line.get("dir", (1, 0)) != (1, 0):
                continue
            chars = [c for span in line["spans"] for c in span.get("chars", [])]
            text = "".join(c["c"] for c in chars)
            for name, (context, label) in PATTERNS.items():
                if not re.search(context, text, re.I):
                    continue
                pattern = label + r"\s*:(?P<blank>[ _\t\u00a0]{3,})"
                for m in re.finditer(pattern, text, re.I):
                    start, end = m.span("blank")
                    blank = m.group("blank")
                    if "_" in blank:
                        # Ignore separating spaces around a printed underscore line.
                        start += blank.index("_")
                        end = m.start("blank") + blank.rindex("_") + 1
                    first, last = chars[start], chars[end - 1]
                    x0 = first["bbox"][0]
                    x1 = last["bbox"][2]
                    baseline = first["origin"][1]
                    if x1 - x0 < 12:
                        continue
                    key = (name, round(x0, 2), round(x1, 2), round(baseline, 2))
                    if key in seen:
                        continue
                    seen.add(key)
                    matches[name].append((x0, x1, baseline))

    fields = {}
    for name, found in matches.items():
        if name == "expiration_date" and not found:
            # Only skip if the label itself is absent, not if its blank is malformed.
            if re.search(EXPIRATION, page.get_text(), re.I):
                raise ValueError("Expiration date label exists but its blank could not be located")
            continue
        if len(found) != 1:
            raise ValueError(f"Expected exactly one usable blank for {name}, found {len(found)}")
        fields[name] = found[0]
    return fields

def fill_pdf_fields(page, fields, values, fontsize=10, minimum_fontsize=7):
    """Validate all placements before drawing any values."""
    placements = []
    for name, (x0, x1, baseline) in fields.items():
        value = values.get(name)
        if value is None or str(value).strip() == "":
            continue
        value = str(value).strip()
        if "\n" in value or "\r" in value:
            raise ValueError(f"{name}: multiline value cannot fit a single-line blank")
        x = x0 + 2
        y = baseline - 1.5
        width = x1 - 2 - x
        size = float(fontsize)
        while size >= minimum_fontsize and fitz.get_text_length(
            value, fontname="helv", fontsize=size
        ) > width:
            size -= 0.5
        if size < minimum_fontsize:
            raise ValueError(f"{name}: value {value!r} exceeds blank width {width:.1f} pt")
        placements.append((name, value, x, y, size))
    for name, value, x, y, size in placements:
        page.insert_text((x, y), value, fontsize=size, fontname="helv",
                         color=(0, 0, 0), overlay=True)
    return placements

def annotate_pdf(input_path, output_path, values):
    """Write a new PDF and return detected fields and placements."""
    if Path(input_path).resolve() == Path(output_path).resolve():
        raise ValueError("Input and output must be different PDFs")
    with fitz.open(input_path) as doc:
        if len(doc) == 0:
            raise ValueError("Empty PDF")
        page = doc[0]
        fields = find_pdf_fields(page)
        placements = fill_pdf_fields(page, fields, values)
        doc.save(str(output_path))
    return fields, placements
