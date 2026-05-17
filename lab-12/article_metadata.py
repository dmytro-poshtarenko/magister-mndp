"""Article metadata and structured abstract for Lab 12."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AbstractBlock:
    """One block of a structured scientific abstract."""

    label: str
    text: str


@dataclass(frozen=True)
class ArticleMetadata:
    """Metadata for the article draft."""

    title: str
    authors: tuple[str, ...]
    affiliation: str
    keywords: tuple[str, ...]
    abstract_blocks: tuple[AbstractBlock, ...]


def article_metadata() -> ArticleMetadata:
    """Return the metadata used in the article draft."""
    return ArticleMetadata(
        title=(
            "Validation of Algorithm Execution Time Measurements Under Increasing "
            "Computational Load"
        ),
        authors=("Student of Software Engineering Master's Program",),
        affiliation="Cherkasy State Technological University",
        keywords=(
            "software engineering",
            "performance measurement",
            "validation",
            "scientific visualization",
        ),
        abstract_blocks=(
            AbstractBlock(
                "Background/Objective",
                (
                    "The study addresses the problem of presenting algorithm performance "
                    "measurements in a form suitable for scientific communication."
                ),
            ),
            AbstractBlock(
                "Methods",
                (
                    "A reproducible experiment was designed to measure execution time under "
                    "increasing computational load and to summarize the result in an IMRaD "
                    "article draft."
                ),
            ),
            AbstractBlock(
                "Results",
                (
                    "The generated measurements show a consistent growth of execution time "
                    "from 18.9 ms at the lowest load to 223.5 ms at the highest load."
                ),
            ),
            AbstractBlock(
                "Conclusion",
                (
                    "The resulting article draft demonstrates how structured abstracts, "
                    "automated bibliography, and publication-ready plots improve the clarity "
                    "and reproducibility of research reporting."
                ),
            ),
        ),
    )


def abstract_text() -> str:
    """Return abstract blocks as a single paragraph."""
    return " ".join(
        f"{block.label}: {block.text}" for block in article_metadata().abstract_blocks
    )


def main() -> None:
    metadata = article_metadata()
    print(metadata.title)
    print("; ".join(metadata.authors))
    print(abstract_text())


if __name__ == "__main__":
    main()
