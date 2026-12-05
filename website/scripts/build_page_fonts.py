"""Subset the two faces used by the project introduction page.

`docs/index.html` and `docs/404.html` set headings, signs and plaques in a
heavy sans, and the introduction sets quoted source text in Song. Both are cut from Noto Sans SC and Noto Serif SC (SIL OFL
1.1) down to the characters those pages actually set in them, at one weight
each, so neither page carries an external font request.

Rebuild after changing any text inside an element whose class list contains
`display`, `sign`, `plaque` or `song`:

    python website/scripts/build_page_fonts.py --sans <NotoSansSC-VF.ttf> --serif <NotoSerifSC-VF.ttf>

Without `--sans` and `--serif` the script looks for those two files in the
operating system's font directory. `--check` only reads: it reports any page
character that the committed subsets do not cover and changes nothing.

A rebuild replaces every glyph, so it should use the source each subset records.
When that file is not at hand, add only the missing characters instead:

    python website/scripts/build_page_fonts.py --extend --sans <NotoSansSC-VF.ttf>

`--extend` leaves a face that has no gap untouched and needs a font only for a
face that has one. The font must be the recorded source or the pinned
supplement below; every glyph and line metric already in the subset is kept,
and `source.json` records which characters came from which font.

Building requires fontTools with WOFF2 support (`pip install fonttools brotli`).
Source fonts: https://github.com/notofonts/noto-cjk
"""

from __future__ import annotations

import argparse
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
PAGES = [ROOT / "docs" / "index.html", ROOT / "docs" / "404.html"]
FONT_DIR = ROOT / "docs" / "assets" / "fonts"
RECORD = FONT_DIR / "source.json"
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
FACES = {
    "display": {"family": "XK Display", "file": "xk-display.woff2", "weight": 900, "classes": {"display", "sign", "plaque"}},
    "song": {"family": "XK Song", "file": "xk-song.woff2", "weight": 600, "classes": {"song"}},
}
ASCII = "".join(chr(code) for code in range(0x20, 0x7F))
PUNCTUATION = "，。：；、？！“”‘’《》（）·—…→"
# Headings the page script rewrites from published data.
SCRIPTED = {"display": "项研究任务已完成的情况待", "song": ""}
# A font that may add missing characters to a committed subset: the same pinned file the handbook's display face uses.
SUPPLEMENTS = {
    "display": {
        "sha256": "d68bafcb48a2707749396aa12bbbd833cb70401f3a9a689fd2902c7e0d295964",
        "url": "https://raw.githubusercontent.com/notofonts/noto-cjk/f8d157532fbfaeda587e826d4cd5b21a49186f7c/Sans/Variable/TTF/Subset/NotoSansSC-VF.ttf",
    },
}
# Line metrics an extended subset keeps from the committed one, so no heading moves.
KEPT_METRICS = {
    "hhea": ("ascent", "descent", "lineGap"),
    "OS/2": ("sTypoAscender", "sTypoDescender", "sTypoLineGap", "usWinAscent", "usWinDescent", "sxHeight", "sCapHeight", "fsSelection"),
}


class FaceText(HTMLParser):
    """Collect the text set in each face, following class tokens down the tree."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, str | None]] = []
        self.text: dict[str, set[str]] = {name: set() for name in FACES}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tokens = set((dict(attrs).get("class") or "").split())
        face = self.stack[-1][1] if self.stack else None
        for name, spec in FACES.items():
            if tokens & spec["classes"]:
                face = name
        if tag not in VOID_TAGS:
            self.stack.append((tag, face))

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                return

    def handle_data(self, data: str) -> None:
        face = self.stack[-1][1] if self.stack else None
        if face:
            self.text[face].update(char for char in data if not char.isspace())


def page_characters(html: str) -> dict[str, str]:
    """Return, per face, every character the page needs from it."""
    parser = FaceText()
    parser.feed(html)
    needed = {}
    for name in FACES:
        chars = parser.text[name] | set(ASCII) | set(PUNCTUATION) | set(SCRIPTED[name])
        needed[name] = "".join(sorted(chars))
    return needed


def missing_characters(html: str, record: dict) -> dict[str, str]:
    """Characters the page sets in a face that its committed subset lacks."""
    needed = page_characters(html)
    gaps = {}
    for name in FACES:
        covered = set(record["faces"][name]["characters"])
        gap = "".join(char for char in needed[name] if char not in covered)
        if gap:
            gaps[name] = gap
    return gaps


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def system_font(name: str) -> Path | None:
    roots = [Path(os.environ[key]) / "Fonts" for key in ("WINDIR", "SystemRoot") if os.environ.get(key)]
    roots += [Path("/usr/share/fonts"), Path("/Library/Fonts"), Path.home() / "Library" / "Fonts"]
    for root in roots:
        if root.is_dir():
            for found in root.rglob(name):
                return found
    return None


def source_identity(font, source: Path) -> dict:
    names = font["name"]
    return {
        "family": names.getDebugName(1),
        "version": names.getDebugName(5),
        "copyright": names.getDebugName(0),
        "sha256": sha256(source),
    }


def cut(font, characters: str, weight: int):
    """Subset a variable source to the given characters and fix it at one weight."""
    from fontTools import subset
    from fontTools.varLib import instancer

    options = subset.Options()
    options.layout_features = ["kern", "locl", "ccmp", "mark", "mkmk"]
    options.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
    options.name_languages = ["*"]
    options.notdef_outline = True
    options.glyph_names = False
    options.hinting = False
    options.desubroutinize = True
    options.drop_tables += ["DSIG", "vhea", "vmtx", "VORG", "BASE"]
    cutter = subset.Subsetter(options)
    cutter.populate(text=characters)
    cutter.subset(font)
    return instancer.instantiateVariableFont(font, {"wght": weight})


def outlines(font, characters) -> dict:
    """Each character's drawn outline and advance, for comparing two fonts."""
    from fontTools.pens.recordingPen import RecordingPen

    cmap, glyphs, drawn = font.getBestCmap(), font.getGlyphSet(), {}
    for char in characters:
        pen = RecordingPen()
        glyph = glyphs[cmap[ord(char)]]
        glyph.draw(pen)
        drawn[char] = (pen.value, glyph.width)
    return drawn


def extend_face(source: Path, name: str, previous: dict, characters: str) -> dict:
    """Add characters to a committed subset, keeping every glyph and line metric it has."""
    import tempfile
    from fontTools import merge
    from fontTools.ttLib import TTFont

    spec = FACES[name]
    target = FONT_DIR / spec["file"]
    if sha256(target) != previous["sha256"]:
        raise ValueError(f"{spec['file']} differs from source.json")
    pinned = SUPPLEMENTS.get(name, {})
    if sha256(source) not in {previous["source"]["sha256"], pinned.get("sha256")}:
        raise ValueError(f"{name}: {source.name} is neither the recorded source nor the pinned supplement; existing glyphs must be retained")
    baseline = TTFont(target, recalcTimestamp=False)
    covered = set(previous["characters"])
    wanted = "".join(char for char in characters if char not in covered)
    font = TTFont(source, recalcTimestamp=False)
    origin = source_identity(font, source)
    font = cut(font, wanted, spec["weight"])
    added = {chr(code) for code in font.getBestCmap()} & set(wanted)
    if added != set(wanted):
        raise ValueError(f"{name}: not in the font given: {''.join(char for char in wanted if char not in added)}")
    if font["head"].unitsPerEm != baseline["head"].unitsPerEm:
        raise ValueError(f"{name}: the font given is drawn on a different em from the committed subset")
    before = outlines(baseline, covered)
    metrics = {table: {field: getattr(baseline[table], field) for field in fields if hasattr(baseline[table], field)}
               for table, fields in KEPT_METRICS.items()}
    with tempfile.TemporaryDirectory(prefix="xikari-page-font-") as temporary:
        base_path, extra_path, out_path = (Path(temporary) / file for file in ("base.ttf", "extra.ttf", spec["file"]))
        baseline.flavor = None
        baseline.save(base_path)
        font.save(extra_path)
        combined = merge.Merger().merge([str(base_path), str(extra_path)])
        # The merger stamps both fields independently of TTFont.recalcTimestamp.
        combined["head"].created = baseline["head"].created
        combined["head"].modified = max(baseline["head"].modified, font["head"].modified)
        for table, fields in metrics.items():
            for field, value in fields.items():
                setattr(combined[table], field, value)
        combined["OS/2"].usWeightClass = spec["weight"]
        combined.recalcTimestamp = False
        combined.flavor = "woff2"
        combined.save(out_path)
        data = out_path.read_bytes()
        check = TTFont(out_path)
        if outlines(check, covered) != before:
            raise ValueError(f"{name}: merging changed glyphs the subset already had")
        check.close()
        combined.close()
    baseline.close()
    font.close()
    target.write_bytes(data)
    supplements = [dict(item) for item in previous.get("supplementalSources", [])]
    supplement = next((item for item in supplements if item["sha256"] == origin["sha256"]), None)
    if supplement is None:
        supplement = {**origin, "characters": ""}
        if origin["sha256"] == pinned.get("sha256"):
            supplement["url"] = pinned["url"]
        supplements.append(supplement)
    supplement["characters"] = "".join(sorted(set(supplement["characters"]) | added))
    return {**previous, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            "characters": "".join(sorted(covered | added)), "supplementalSources": supplements}


def build_face(source: Path, name: str, characters: str) -> dict:
    from fontTools.ttLib import TTFont

    spec = FACES[name]
    font = TTFont(source, recalcTimestamp=False)
    source_record = source_identity(font, source)
    font = cut(font, characters, spec["weight"])
    for record in list(font["name"].names):
        if record.nameID in (1, 4, 16):
            font["name"].setName(spec["family"], record.nameID, record.platformID, record.platEncID, record.langID)
        elif record.nameID == 6:
            font["name"].setName(spec["family"].replace(" ", ""), 6, record.platformID, record.platEncID, record.langID)
        elif record.nameID in (2, 17):
            font["name"].setName("Regular", record.nameID, record.platformID, record.platEncID, record.langID)
    font["OS/2"].usWeightClass = spec["weight"]
    font.flavor = "woff2"
    target = FONT_DIR / spec["file"]
    font.save(target)
    covered = "".join(sorted(chr(code) for code in font.getBestCmap() if chr(code) in set(characters)))
    return {
        "family": spec["family"],
        "file": spec["file"],
        "weight": spec["weight"],
        "bytes": target.stat().st_size,
        "sha256": sha256(target),
        "source": source_record,
        "characters": covered,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sans", type=Path, help="Noto Sans SC variable font")
    parser.add_argument("--serif", type=Path, help="Noto Serif SC variable font")
    parser.add_argument("--check", action="store_true", help="report uncovered page characters and change nothing")
    parser.add_argument("--extend", action="store_true", help="add only the missing characters and keep the committed glyphs")
    args = parser.parse_args()
    html = "".join(page.read_text(encoding="utf-8") for page in PAGES)

    if args.check:
        record = json.loads(RECORD.read_text(encoding="utf-8"))
        gaps = missing_characters(html, record)
        stale = [face["file"] for face in record["faces"].values() if sha256(FONT_DIR / face["file"]) != face["sha256"]]
        for name, gap in gaps.items():
            print(f"{name}: {len(gap)} uncovered: {gap}")
        for file in stale:
            print(f"{file}: bytes differ from source.json")
        if not gaps and not stale:
            print("page fonts cover every character set in them")
        return 1 if gaps or stale else 0

    sources = {"display": args.sans or system_font("NotoSansSC-VF.ttf"), "song": args.serif or system_font("NotoSerifSC-VF.ttf")}
    if args.extend:
        record = json.loads(RECORD.read_text(encoding="utf-8"))
        gaps = missing_characters(html, record)
        if not gaps:
            print("page fonts already cover every character set in them; unchanged")
            return 0
        absent = [name for name in gaps if not sources[name] or not sources[name].is_file()]
        if absent:
            print("source font not found for: " + ", ".join(absent) + "; pass --sans or --serif", file=sys.stderr)
            return 2
        try:
            for name, gap in gaps.items():
                record["faces"][name] = extend_face(sources[name], name, record["faces"][name], gap)
        except ValueError as error:
            print(error, file=sys.stderr)
            return 2
        RECORD.write_bytes((json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        for name in gaps:
            face = record["faces"][name]
            print(f"{face['file']}: added {gaps[name]}; {len(face['characters'])} characters, {face['bytes']} bytes")
        return 0
    absent = [name for name, path in sources.items() if not path or not path.is_file()]
    if absent:
        print("source font not found for: " + ", ".join(absent) + "; pass --sans and --serif", file=sys.stderr)
        return 2
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    needed = page_characters(html)
    faces = {name: build_face(sources[name], name, needed[name]) for name in FACES}
    record = {"license": "SIL Open Font License 1.1", "licenseFile": "OFL.txt", "faces": faces}
    RECORD.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, face in faces.items():
        print(f"{face['file']}: {len(face['characters'])} characters, {face['bytes']} bytes")
        uncovered = "".join(char for char in needed[name] if char not in set(face["characters"]))
        if uncovered:
            print(f"  not in the source font: {uncovered}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
