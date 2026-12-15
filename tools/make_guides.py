"""Build the PDF versions of the user guides (docs/guide/*.md -> *.pdf).

Markdown -> styled HTML (A4, print CSS) -> PDF with headless Google Chrome.
Chrome runs with a throwaway profile directory, so it doesn't touch the
user's own browser profile.

usage: python make_guides.py [docs/guide]
"""
import sys, os, glob, subprocess, tempfile
import markdown

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
@page { size: A4; margin: 16mm 16mm 18mm 16mm; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: -apple-system, "Helvetica Neue", Helvetica, Arial, sans-serif;
       font-size: 11.5pt; line-height: 1.5; color: #1d2330; }
h1 { font-size: 30pt; color: #12376b; margin: 0 0 4mm 0; line-height: 1.15; }
h1 + h3 { font-size: 14pt; font-weight: normal; color: #4a5568; margin-top: 0; }
h2 { font-size: 18pt; color: #12376b; border-bottom: 2px solid #c9d6ea; padding-bottom: 2mm;
     margin-top: 9mm; break-after: avoid; }
h2.newpage { break-before: page; margin-top: 0; }
h3 { font-size: 13pt; color: #1f4f8f; margin-top: 6mm; break-after: avoid; }
p, li { orphans: 3; widows: 3; }
img { max-width: 100%; max-height: 92mm; display: block; margin: 3mm auto; break-inside: avoid; }
table { border-collapse: collapse; width: 100%; margin: 3mm 0 5mm 0; font-size: 10.5pt;
        break-inside: avoid; }
th { background: #12376b; color: white; text-align: left; padding: 2mm 3mm; }
td { border-bottom: 1px solid #dde3ec; padding: 1.8mm 3mm; vertical-align: top; }
tr:nth-child(even) td { background: #f4f7fb; }
td img { margin: 0 auto; max-height: 62mm; }
img[src*="position_"] { max-height: 62mm; }
img[src*="position_resin"] { max-height: 50mm; }
img[src*="drawing"] { max-height: 150mm; width: 100%; }
code { font-family: Menlo, monospace; font-size: 9.5pt; background: #eef2f7; padding: 0.3mm 1.2mm;
       border-radius: 1mm; word-break: break-all; }
blockquote { margin: 4mm 0; padding: 3mm 5mm; background: #fff6e0; border-left: 4px solid #f0a500;
             break-inside: avoid; }
blockquote p { margin: 0; }
em { color: #4a5568; }
hr { border: none; margin: 0; }
a { color: #1f4f8f; text-decoration: none; }
.cover-note { margin-top: 8mm; color: #4a5568; font-size: 10pt; }
"""

# sections that start on a new page (by number at the start of the h2 text)
NEW_PAGE = ("2.", "3.", "5.", "6.", "7.", "8.", "10.", "12.")


def build(md_path):
    with open(md_path, encoding="utf-8") as f:
        text = f.read()
    html = markdown.markdown(text, extensions=["tables", "toc", "sane_lists"])
    for n in NEW_PAGE:
        html = html.replace(f'<h2 id="{n.rstrip(".")}', f'<h2 class="newpage" id="{n.rstrip(".")}')
    lang = "nl" if "_NL" in md_path else "en"
    doc = f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8">
<title>{os.path.basename(md_path)}</title><style>{CSS}</style></head><body>{html}</body></html>"""
    folder = os.path.dirname(os.path.abspath(md_path))
    tmp_html = os.path.join(folder, "_build_tmp.html")
    with open(tmp_html, "w", encoding="utf-8") as f:
        f.write(doc)
    out = md_path[:-3] + ".pdf"
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={prof}", "--virtual-time-budget=8000",
                        f"--print-to-pdf={os.path.abspath(out)}", "file://" + tmp_html],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(tmp_html)
    print("wrote", out)


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "docs/guide"
    for md in sorted(glob.glob(os.path.join(folder, "*.md"))):
        build(md)
