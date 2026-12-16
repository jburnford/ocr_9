# ocr_9: raw OCR text

Machine-read text (Chandra 2) of *The Tropical Agriculturist* (Colombo), the journal of planting and tropical
agriculture, from its first volume (1881–82) to 1945. Read from scans on the Internet Archive: 253 documents (annual volumes, and single issues where only
those are digitised), 63,680 pages.

This is raw OCR, uncorrected, as the model produced it. It is a data repository: research projects cite and display
passages from these files. The landing page for all the OCR repositories is [jimclifford.ca/ocr](https://jimclifford.ca/ocr/).
The article-by-article edition built from this text, with a viewer, is
[tropical-agriculturist](https://github.com/jburnford/tropical-agriculturist) ([viewer](https://jimclifford.ca/tropical-agriculturist/viewer/)).

## Layout

| Path | What |
|---|---|
| `manifest/volumes.tsv` | One row per document: archive.org identifier, title, date, the scan it was read from (`source_url`), pages, OCR settings and dates, licence, and the path of its text |
| `manifest/pieces.tsv` | Each document's OCR output and run date |
| `text/<id>/<id>.md` | The whole document as one Markdown file. Tables are HTML `<table>` elements |
| `text/<id>/<id>_metadata.json` | Chandra's page metadata (page size, token counts), `page_num` = scan page |
| `scripts/build_ocr_release.py` | Builds this tree from the OCR output folders |

**Page markers.** A line of the form `12------…` opens scan page 12 (pages count from 0, in the order of the PDF;
page 0 has no marker). Running heads and folios were kept.

## Citing a passage

Cite the journal by volume, date and page as usual, and point to the OCR text at a fixed commit, so that line
numbers never move:

    https://raw.githubusercontent.com/jburnford/ocr_9/<commit>/text/<id>/<id>.md

## OCR

Chandra 2 (`datalab-to/chandra-ocr-2`), headers and footers kept, paginated, 2026, on the Nibi, Trillium and plato
clusters. This is the project's `output_v6`: after the first run, pages were re-read where headers and footers had
been dropped, and repaired where they were faint, showed through from the reverse, or held tables the model had
summarised or set side by side. Five 1906–1909 volumes have running heads on fewer than half their pages; their text
is otherwise complete. Known limits: rows of large tables can slip; images are described in alt text, not included.

## Licences

- **CC0 1.0**: the OCR text is dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).

## Contact

Jim Clifford, HGIS Lab, University of Saskatchewan.
