"""Run-Length Encoding implementation for induction experiments."""

from __future__ import annotations

type RleRun = tuple[str, int]


def rle_encode(text: str) -> list[RleRun]:
    """Encode text into runs of (character, count)."""
    if not text:
        return []
    encoded: list[RleRun] = []
    current = text[0]
    count = 1
    for char in text[1:]:
        if char == current:
            count += 1
            continue
        encoded.append((current, count))
        current = char
        count = 1
    encoded.append((current, count))
    return encoded


def rle_decode(encoded: list[RleRun]) -> str:
    """Decode runs of (character, count) back into text."""
    parts: list[str] = []
    for char, count in encoded:
        if len(char) != 1:
            raise ValueError("RLE run character must contain exactly one symbol")
        if count <= 0:
            raise ValueError("RLE run count must be positive")
        parts.append(char * count)
    return "".join(parts)


def encoded_symbol_count(encoded: list[RleRun]) -> int:
    """Return the number of runs in an encoded representation."""
    return len(encoded)


def encoded_total_count(encoded: list[RleRun]) -> int:
    """Return the total decoded length implied by encoded runs."""
    return sum(count for _, count in encoded)


def main() -> None:
    examples = ["", "AAA", "AB", "AAABCCDDDD", "111223"]
    for example in examples:
        encoded = rle_encode(example)
        decoded = rle_decode(encoded)
        print(f"{example!r} -> {encoded!r} -> {decoded!r}")


if __name__ == "__main__":
    main()
