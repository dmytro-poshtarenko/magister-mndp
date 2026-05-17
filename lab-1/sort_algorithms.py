"""Sorting implementations for Lab 1 empirical comparison (English-only identifiers).

BubbleSort — naive O(n^2) in-place baseline.
QuickSort — iterative Lomuto partition (no recursion depth issues on large n).
"""

from __future__ import annotations


def bubble_sort(values: list[int]) -> None:
    """Sort ``values`` in ascending order in-place (best-case early exit)."""
    n = len(values)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if values[j] > values[j + 1]:
                values[j], values[j + 1] = values[j + 1], values[j]
                swapped = True
        if not swapped:
            break


def _lomuto_partition(arr: list[int], low: int, high: int) -> int:
    """Partition using last-element pivot after median-of-three stabilization."""
    mid = (low + high) // 2
    trio = [(arr[low], low), (arr[mid], mid), (arr[high], high)]
    _, pivot_idx = sorted(trio, key=lambda t: t[0])[1]
    arr[pivot_idx], arr[high] = arr[high], arr[pivot_idx]
    pivot = arr[high]
    i = low
    for j in range(low, high):
        if arr[j] <= pivot:
            arr[i], arr[j] = arr[j], arr[i]
            i += 1
    arr[i], arr[high] = arr[high], arr[i]
    return i


def quick_sort(values: list[int]) -> list[int]:
    """Return a new ascending-sorted copy using iterative quicksort (auxiliary stack)."""
    arr = list(values)
    n = len(arr)
    if n <= 1:
        return arr
    stack: list[tuple[int, int]] = [(0, n - 1)]
    while stack:
        low, high = stack.pop()
        if low >= high:
            continue
        pivot_idx = _lomuto_partition(arr, low, high)
        stack.append((low, pivot_idx - 1))
        stack.append((pivot_idx + 1, high))
    return arr
