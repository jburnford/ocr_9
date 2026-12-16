"""Build a raw OCR release tree: one plain-text file per item, plus a manifest.

usage:  python3 -I build_ocr_release.py INPUTS.tsv OUT_DIR

INPUTS.tsv (tab-separated, header row), one row per item:
  volume_id     identifier of the item (the scan's identifier where it has one)
  title, date, contributor, source_url, repository, licence, group
  ocr_config    the Chandra command line used
  pieces        ';'-separated "FOLDER@FIRST" entries, in page order. FOLDER holds one Chandra output
                (<name>.md + <name>_metadata.json, possibly one level down), or is that _metadata.json file itself; FIRST is the 0-based scan page
                of the piece's first page.

Writes OUT_DIR/text/<volume_id>/<volume_id>.md          the pieces joined, page markers renumbered to scan pages
       OUT_DIR/text/<volume_id>/<volume_id>_metadata.json  Chandra's per-page metadata, page_num = scan page
       OUT_DIR/manifest/volumes.tsv, OUT_DIR/manifest/pieces.tsv

Page markers follow Chandra's convention: a line "N" + dashes opens scan page N (0-based); page 0 has none.
Nothing in the source folders is changed.
"""
import csv, json, os, re, sys, time
from pathlib import Path

MARK = re.compile(r"^(\d+)(-{20,})$")
inp, OUT = Path(sys.argv[1]), Path(sys.argv[2])
if (OUT / "text").exists():
    sys.exit(f"{OUT}/text exists; build into a new folder")


def find_output(folder):
    folder = Path(folder)
    if folder.name.endswith("_metadata.json"):  # a piece may name its metadata file directly
        metas = [folder]
    else:
        metas = sorted(folder.glob("*_metadata.json")) or sorted(folder.glob("*/*_metadata.json"))
    if len(metas) != 1:
        raise SystemExit(f"{folder}: expected one *_metadata.json, found {len(metas)}")
    meta = metas[0]
    md = meta.with_name(meta.name[: -len("_metadata.json")] + ".md")
    if not md.exists():
        raise SystemExit(f"{folder}: no {md.name}")
    return md, meta


vol_rows, piece_rows = [], []
for r in csv.DictReader(open(inp), delimiter="\t"):
    vid = r["volume_id"]
    dest = OUT / "text" / vid
    dest.mkdir(parents=True, exist_ok=True)
    pages_meta, total_pages, nbytes, dates = [], 0, 0, set()
    with open(dest / f"{vid}.md", "w", encoding="utf-8", newline="\n") as fo:
        for i, spec in enumerate(r["pieces"].split(";")):
            folder, first = spec.rsplit("@", 1)
            first = int(first)
            md, meta = find_output(folder)
            m = json.load(open(meta))
            n = int(m.get("num_pages") or 0)
            text = open(md, encoding="utf-8", errors="replace").read()
            out_lines = []
            if i > 0:  # piece's first page needs its own marker in the joined file
                out_lines.append(f"{first}{'-' * 48}")
            for line in text.split("\n"):
                mm = MARK.match(line)
                out_lines.append(f"{int(mm.group(1)) + first}{mm.group(2)}" if mm else line)
            body = "\n".join(out_lines).rstrip("\n") + "\n"
            fo.write(body)
            nbytes += len(body.encode("utf-8"))
            for p in m.get("pages", []):
                p = dict(p)
                p["page_num"] = int(p.get("page_num", 0)) + first
                pages_meta.append(p)
            total_pages += n
            d = time.strftime("%Y-%m-%d", time.gmtime(md.stat().st_mtime))
            dates.add(d)
            piece_rows.append([vid, md.stem, first, n, d])
    meta_out = {"volume_id": vid, "num_pages": total_pages, "pieces": len(r["pieces"].split(";")),
                "pages": sorted(pages_meta, key=lambda p: p["page_num"])}
    json.dump(meta_out, open(dest / f"{vid}_metadata.json", "w"), indent=1)
    vol_rows.append([vid, r.get("title", ""), r.get("date", ""), r.get("contributor", ""), r.get("source_url", ""),
                     r.get("repository", ""), r.get("group", ""), total_pages, len(r["pieces"].split(";")), nbytes,
                     "Chandra 2 (datalab-to/chandra-ocr-2)", r.get("ocr_config", ""), ";".join(sorted(dates)),
                     r.get("licence", ""), f"text/{vid}/{vid}.md"])

(OUT / "manifest").mkdir(parents=True, exist_ok=True)
with open(OUT / "manifest" / "volumes.tsv", "w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["volume_id", "title", "date", "contributor", "source_url", "repository", "group", "pages", "pieces",
                "md_bytes", "ocr_engine", "ocr_config", "ocr_dates", "licence", "text_path"])
    w.writerows(sorted(vol_rows))
with open(OUT / "manifest" / "pieces.tsv", "w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["volume_id", "piece", "first_scan_page", "pages", "ocr_date"])
    w.writerows(piece_rows)
print(f"{len(vol_rows)} items, {sum(v[7] for v in vol_rows):,} pages, {sum(v[9] for v in vol_rows) / 1e6:,.0f} MB")
