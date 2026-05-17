"""BibTeX bibliography entries for Lab 12."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BibEntry:
    """One BibTeX entry."""

    entry_type: str
    citation_key: str
    fields: dict[str, str]


def bibliography_entries() -> tuple[BibEntry, ...]:
    """Return required book, article, and conference entries."""
    return (
        BibEntry(
            "book",
            "sommerville2011",
            {
                "author": "Sommerville, Ian",
                "title": "Software Engineering",
                "publisher": "Pearson",
                "year": "2011",
                "edition": "9",
            },
        ),
        BibEntry(
            "article",
            "knuth1974",
            {
                "author": "Knuth, Donald E.",
                "title": "Computer Programming as an Art",
                "journal": "Communications of the ACM",
                "volume": "17",
                "number": "12",
                "pages": "667--673",
                "year": "1974",
                "publisher": "ACM",
            },
        ),
        BibEntry(
            "inproceedings",
            "basili1996",
            {
                "author": "Basili, Victor R. and Briand, Lionel C. and Melo, Walcelio L.",
                "title": (
                    "A Validation of Object-Oriented Design Metrics as Quality Indicators"
                ),
                "booktitle": (
                    "Proceedings of the 1996 International Conference on Software Engineering"
                ),
                "pages": "533--544",
                "year": "1996",
                "organization": "IEEE Computer Society",
            },
        ),
    )


def render_bibtex(entries: tuple[BibEntry, ...] | None = None) -> str:
    """Render bibliography entries as BibTeX text."""
    selected_entries = entries or bibliography_entries()
    rendered: list[str] = []
    for entry in selected_entries:
        lines = [f"@{entry.entry_type}{{{entry.citation_key},"]
        for key, value in entry.fields.items():
            lines.append(f"  {key} = {{{value}}},")
        lines[-1] = lines[-1].rstrip(",")
        lines.append("}")
        rendered.append("\n".join(lines))
    return "\n\n".join(rendered) + "\n"


def citation_keys() -> tuple[str, ...]:
    """Return citation keys used in the report."""
    return tuple(entry.citation_key for entry in bibliography_entries())


def main() -> None:
    print(render_bibtex())


if __name__ == "__main__":
    main()
