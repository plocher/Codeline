"""Build UP-Oakland-Sub-layout-review.pdf from the Markdown report and its SVG sheets.

    uv run python docs/research/seth-cats-41/review_pdf.py

Pipeline: pandoc (GFM to one HTML page, beside the Markdown so pages/*.svg resolve), then headless
Chrome prints it to PDF. Needs pandoc on the PATH and Google Chrome; pass another Chrome or
Chromium executable as the first argument. The PDF is rebuilt by hand after the report changes.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CSS = """
@page { size: Letter; margin: 16mm 15mm; }
body { font-family: Helvetica, Arial, sans-serif; font-size: 10.5pt; line-height: 1.4; color: #222; max-width: none; }
h1 { font-size: 20pt; } h2 { font-size: 15pt; margin-top: 1.4em; border-bottom: 1px solid #bbb; break-before: page; }
h3 { font-size: 12.5pt; } h4 { font-size: 11pt; margin-bottom: 0.2em; break-after: avoid; }
h1 + p + h2 { break-before: auto; }
code { font-family: Menlo, monospace; font-size: 90%; background: #f2f2f2; padding: 0 2px; }
table { border-collapse: collapse; width: 100%; font-size: 8.5pt; margin: 0.8em 0; }
th, td { border: 1px solid #bbb; padding: 3px 5px; text-align: left; vertical-align: top; }
th { background: #eee; } tr { break-inside: avoid; }
@page wide { size: Letter landscape; margin: 12mm; }
p:has(> img) { page: wide; margin: 0; }                 /* each drawing on a landscape page of its own */
img { display: block; max-width: 100%; max-height: 185mm; margin: 0 auto; }
ul { padding-left: 1.3em; } li { margin: 0.15em 0; }
"""


def main(chrome=CHROME):
    html, pdf, css = HERE / "review.tmp.html", HERE / "UP-Oakland-Sub-layout-review.pdf", HERE / "review.tmp.css"
    css.write_text(CSS, encoding="utf-8")
    try:
        subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "-s", "--metadata", "title=UP Oakland Sub: layout review",
                        "--metadata", "lang=en", "-c", css.name, "-o", str(html), str(HERE / "UP-Oakland-Sub-layout-review.md")],
                       check=True)
        text = html.read_text(encoding="utf-8")                      # the report has its own first heading
        start, end = text.find('<header id="title-block-header">'), text.find("</header>")
        if start >= 0:
            html.write_text(text[:start] + text[end + len("</header>"):], encoding="utf-8")
        subprocess.run([chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}",
                        html.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        html.unlink(missing_ok=True)
        css.unlink(missing_ok=True)
    print(f"wrote {pdf}")


if __name__ == "__main__":
    main(*sys.argv[1:2])
