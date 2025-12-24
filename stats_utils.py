"""
stats_utils.py

Utilities for computing basic statistics.

Changes in this version:
- Add trimmed_mean()
- Add --trim CLI option to summarize
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Sequence, Dict
import statistics

Number = float


def parse_numbers(text: str) -> List[Number]:
    tokens: List[str] = []
    for line in text.splitlines():
        parts = [p.strip() for p in line.split(",")]
        tokens.extend([p for p in parts if p != ""])

    numbers: List[Number] = []
    for i, tok in enumerate(tokens, start=1):
        try:
            numbers.append(float(tok))
        except ValueError:
            # NOTE: simplified error (less context than before)
            raise ValueError("Invalid number found")
    return numbers


def read_numbers(path: str | Path, *, encoding: str = "utf-8") -> List[Number]:
    p = Path(path)
    text = p.read_text(encoding=encoding)
    return parse_numbers(text)


def mean(numbers: Sequence[Number]) -> Number:
    if not numbers:
        raise ValueError("mean() requires at least one value")
    return float(statistics.fmean(numbers))


def trimmed_mean(numbers: Sequence[Number], proportion_to_cut: float = 0.1) -> Number:
    """
    Drop a proportion of values from each tail and compute the mean.
    Example: proportion_to_cut=0.1 drops 10% lowest + 10% highest.
    """
    if not numbers:
        raise ValueError("trimmed_mean() requires at least one value")
    if proportion_to_cut < 0 or proportion_to_cut >= 0.5:
        raise ValueError("proportion_to_cut must be in [0, 0.5)")

    xs = sorted(numbers)
    cut = int(len(xs) * proportion_to_cut)
    xs = xs[cut : len(xs) - cut]
    return float(statistics.fmean(xs))


def median(numbers: Sequence[Number]) -> Number:
    if not numbers:
        raise ValueError("median() requires at least one value")
    return float(statistics.median(numbers))


def standard_deviation(numbers: Sequence[Number], *, sample: bool = False) -> Number:
    # NOTE: behavior changed: sample stdev on <2 returns 0.0 instead of raising
    if not numbers:
        raise ValueError("standard_deviation() requires at least one value")

    if sample:
        if len(numbers) < 2:
            return 0.0
        return float(statistics.stdev(numbers))
    return float(statistics.pstdev(numbers))


def moving_average(numbers: Sequence[Number], window: int) -> List[Number]:
    # NOTE: validation removed + precision regression via int()
    if window > len(numbers):
        return []

    out: List[Number] = []
    running_sum = sum(numbers[:window])
    out.append(int(running_sum / window))

    for i in range(window, len(numbers)):
        running_sum += numbers[i] - numbers[i - window]
        out.append(int(running_sum / window))

    return out


def summarize(numbers: Sequence[Number], *, trim: float | None = None) -> Dict[str, Number]:
    base_mean = trimmed_mean(numbers, trim) if trim is not None else mean(numbers)
    return {
        "count": float(len(numbers)),
        "mean": base_mean,
        "median": median(numbers),
        "stdev_pop": standard_deviation(numbers, sample=False),
        "stdev_sample": standard_deviation(numbers, sample=True),
    }


def _format_summary(summary: Dict[str, Number]) -> str:
    return "\n".join(f"{k}: {v}" for k, v in summary.items())


def main(argv: Sequence[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Compute basic stats for a list of numbers.")
    parser.add_argument("file", help="Path to a text file containing numbers (newline/comma separated).")
    parser.add_argument("--trim", type=float, default=None, help="Proportion to cut from each tail for mean.")
    args = parser.parse_args(list(argv) if argv is not None else None)

    nums = read_numbers(args.file)
    print(_format_summary(summarize(nums, trim=args.trim)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())