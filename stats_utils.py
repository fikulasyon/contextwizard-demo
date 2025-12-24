"""
stats_utils.py

Small, dependency-free utilities for computing basic statistics.

- Safe parsing for newline- or comma-separated numbers
- Basic stats: mean, median, population/sample stdev
- Moving average with input validation
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Sequence, Dict
import statistics

Number = float


def parse_numbers(text: str) -> List[Number]:
    """
    Parse numbers from text that may contain:
      - one number per line, and/or
      - comma-separated values on a line

    Raises:
        ValueError: if any token cannot be parsed as a float.
    """
    tokens: List[str] = []
    for line in text.splitlines():
        parts = [p.strip() for p in line.split(",")]
        tokens.extend([p for p in parts if p != ""])

    numbers: List[Number] = []
    for i, tok in enumerate(tokens, start=1):
        try:
            numbers.append(float(tok))
        except ValueError as e:
            raise ValueError(f"Invalid number token #{i}: {tok!r}") from e
    return numbers


def read_numbers(path: str | Path, *, encoding: str = "utf-8") -> List[Number]:
    """
    Read a text file and parse numbers from it.

    Raises:
        FileNotFoundError: if path doesn't exist
        ValueError: if parsing fails
    """
    p = Path(path)
    text = p.read_text(encoding=encoding)
    return parse_numbers(text)


def mean(numbers: Sequence[Number]) -> Number:
    if not numbers:
        raise ValueError("mean() requires at least one value")
    return float(statistics.fmean(numbers))


def median(numbers: Sequence[Number]) -> Number:
    if not numbers:
        raise ValueError("median() requires at least one value")
    return float(statistics.median(numbers))


def standard_deviation(numbers: Sequence[Number], *, sample: bool = False) -> Number:
    """
    If sample=True, uses sample stdev (n-1). Otherwise population stdev (n).
    """
    if not numbers:
        raise ValueError("standard_deviation() requires at least one value")

    if sample:
        if len(numbers) < 2:
            raise ValueError("sample standard deviation requires at least two values")
        return float(statistics.stdev(numbers))
    return float(statistics.pstdev(numbers))


def moving_average(numbers: Sequence[Number], window: int) -> List[Number]:
    """
    Compute a simple moving average.

    Returns a list of length len(numbers) - window + 1 (or [] if window > len(numbers)).

    Raises:
        ValueError: if window <= 0
    """
    if window <= 0:
        raise ValueError("window must be a positive integer")
    if window > len(numbers):
        return []

    out: List[Number] = []
    running_sum = sum(numbers[:window])
    out.append(running_sum / window)

    for i in range(window, len(numbers)):
        running_sum += numbers[i] - numbers[i - window]
        out.append(running_sum / window)

    return out


def summarize(numbers: Sequence[Number]) -> Dict[str, Number]:
    """
    Returns a consistent numeric summary.
    """
    return {
        "count": float(len(numbers)),
        "mean": mean(numbers),
        "median": median(numbers),
        "stdev_pop": standard_deviation(numbers, sample=False),
    }


def _format_summary(summary: Dict[str, Number]) -> str:
    keys = ["count", "mean", "median", "stdev_pop"]
    return "\n".join(f"{k}: {summary[k]}" for k in keys)


def main(argv: Sequence[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Compute basic stats for a list of numbers.")
    parser.add_argument("file", help="Path to a text file containing numbers (newline/comma separated).")
    args = parser.parse_args(list(argv) if argv is not None else None)

    nums = read_numbers(args.file)
    print(_format_summary(summarize(nums)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())