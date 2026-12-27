"""Typeset reports/paper/paper.md as a PDF. Needs: uv run --group paper"""

from pathlib import Path

import pypandoc
import typst

PAPER = Path(__file__).resolve().parents[1] / "reports" / "paper"
STYLE = """
#set par(justify: true)
#show title: set text(hyphenate: false)
#show figure.where(kind: image): set image(width: 82%)
#set table(stroke: none, inset: (x: 5pt, y: 4pt))
#show table: set text(size: 9pt)
#show table: set par(justify: false)
#show figure.caption: set text(size: 9pt)
#show figure.where(kind: table): set figure.caption(position: top)
#show figure.where(kind: table): set block(breakable: false)
#show link: set text(fill: rgb("#1a4f8a"))
"""


def main() -> None:
    source = PAPER / "paper.typ"
    pypandoc.convert_file(
        str(PAPER / "paper.md"),
        "typst",
        outputfile=str(source),
        extra_args=[
            "--standalone",
            "--citeproc",
            f"--resource-path={PAPER}",
            f"--bibliography={PAPER / 'references.bib'}",
            f"--csl={PAPER / 'apa.csl'}",
            "--variable=papersize:a4",
            "--variable=fontsize:10.5pt",
            "--variable=mainfont:Libertinus Serif",
            "--variable=section-numbering:1.1",
            f"--variable=header-includes:{STYLE}",
        ],
    )
    typst.compile(str(source), output=str(PAPER / "paper.pdf"), root=str(PAPER.parent))
    source.unlink()
    print("Saved reports/paper/paper.pdf")


if __name__ == "__main__":
    main()
